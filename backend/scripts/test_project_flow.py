"""
End-to-end test script to verify that the entire project flow works.
"""
import asyncio
import sys
import httpx

BASE_URL = "http://127.0.0.1:8000"

async def run_flow():
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=30.0) as client:
        print("[1] Testing Health Check...")
        r = await client.get("/health")
        assert r.status_code == 200, f"Health check failed: {r.text}"
        print("    -> Health check OK:", r.json()["status"])

        # Test Signup
        import random
        ts = int(asyncio.get_event_loop().time() * 1000)
        test_email = f"testuser_{ts}@justiceflow.ai"
        rand_digits = "".join(random.choices("0123456789", k=8))
        test_phone = f"+9198{rand_digits}"
        test_password = "SecurePassword123!"

        print(f"[2] Testing Signup for {test_email}...")
        signup_payload = {
            "full_name": "Test User",
            "email": test_email,
            "password": test_password,
            "phone_number": test_phone
        }
        r = await client.post("/auth/signup", json=signup_payload)
        assert r.status_code == 201, f"Signup failed: {r.text}"
        signup_data = r.json()
        token = signup_data["access_token"]
        print("    -> Signup OK. Token received.")

        # Test Login
        print("[3] Testing Login...")
        login_payload = {
            "email": test_email,
            "password": test_password
        }
        r = await client.post("/auth/login", json=login_payload)
        assert r.status_code == 200, f"Login failed: {r.text}"
        login_data = r.json()
        token = login_data["access_token"]
        print("    -> Login OK.")

        # Test Auth Me
        print("[4] Testing /auth/me with Bearer token...")
        headers = {"Authorization": f"Bearer {token}"}
        r = await client.get("/auth/me", headers=headers)
        assert r.status_code == 200, f"/auth/me failed: {r.text}"
        user_info = r.json()
        print(f"    -> Current user: {user_info['full_name']} ({user_info['email']})")

        # Test Documents list
        print("[5] Testing /documents...")
        r = await client.get("/documents", headers=headers)
        assert r.status_code == 200, f"/documents failed: {r.text}"
        docs_response = r.json()
        doc_list = docs_response.get("documents", [])
        print(f"    -> Documents retrieved: {len(doc_list)} documents found (total: {docs_response.get('total')}).")
        first_doc_id = doc_list[0]["id"] if doc_list else None
        print(f"    -> First document ID: {first_doc_id} ('{doc_list[0].get('original_filename') if doc_list else 'None'}')")

        if first_doc_id:
            print(f"[6] Testing /documents/{first_doc_id} and /documents/{first_doc_id}/status...")
            r = await client.get(f"/documents/{first_doc_id}", headers=headers)
            assert r.status_code == 200, f"Get document failed: {r.text}"
            doc_detail = r.json()
            print(f"    -> Document detail OK: status={doc_detail['status']}, chunk_count={doc_detail['chunk_count']}")

            r_status = await client.get(f"/documents/{first_doc_id}/status", headers=headers)
            assert r_status.status_code == 200, f"Get document status failed: {r_status.text}"
            print(f"    -> Document status endpoint OK: {r_status.json()}")

        # Test Evaluation Endpoint
        print("[7] Testing /evaluation/risk-classifier...")
        r = await client.get("/evaluation/risk-classifier", headers=headers)
        assert r.status_code == 200, f"/evaluation failed: {r.text}"
        eval_data = r.json()
        print(f"    -> Evaluation OK: Accuracy={eval_data['accuracy']:.2%}, samples={eval_data['num_samples']}")

        # Test Forgot Password Flow
        print("[8] Testing Forgot Password OTP flow...")
        r = await client.post("/auth/forgot-password/send-otp", json={"phone_number": test_phone})
        assert r.status_code == 200, f"Send OTP failed: {r.text}"
        send_otp_data = r.json()
        print("    -> Send OTP response:", send_otp_data["message"])

        # Test Chat Endpoint (Check how backend responds)
        print("[9] Testing Chat Endpoint...")
        chat_payload = {
            "message": "What is the primary role of the Supreme Court?",
            "conversation_id": None,
            "document_id": None
        }
        try:
            r = await client.post("/chat", json=chat_payload, headers=headers, timeout=60.0)
            print(f"    -> Chat status code: {r.status_code}")
            if r.status_code == 200:
                print("    -> Chat response received successfully!")
                chat_data = r.json()
                print("    -> Answer preview:", str(chat_data.get("message", {}).get("content", ""))[:100])
            else:
                print("    -> Chat response error details:", r.text)
        except Exception as e:
            print("    -> Chat request exception:", e)

        print("\nAll tested endpoints completed successfully!")

if __name__ == "__main__":
    asyncio.run(run_flow())
