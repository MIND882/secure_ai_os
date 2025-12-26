from secure_ai_guard.client import SecureAIClient

# 👇 apna real JWT access token paste karo
ACCESS_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzY2NzU0MjA0LCJpYXQiOjE3NjY3NTA2MDQsImp0aSI6ImM0MTg0YzNlY2IxZjRhZGI4M2RiMWIzNzg0NGFlNzc0IiwidXNlcl9pZCI6IjEifQ.aw6l1uvN6XWnjEFXlbgropP9iAjvmiF8F93cpDvNU4M"

client = SecureAIClient(
    base_url="http://127.0.0.1:8001",
    access_token=ACCESS_TOKEN,
)

print("=== TEST 1: Allowed action ===")
result = client.execute(
    action_type="read_data",
    resource="users",
)
print(result)

print("\n=== TEST 2: Policy denied action ===")
try:
    client.execute(
        action_type="delete_db",
        resource="users",
    )
except Exception as e:
    print(type(e).__name__, ":", e)
