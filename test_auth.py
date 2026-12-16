from auth import (
    create_user,
    delete_user,
    get_connection,
    hash_password,
    login,
    seed_demo_users,
    verify_password,
)


def run_tests():
  # 1. test hashing
  hashed = hash_password("Secret123!")
  assert hashed != "Secret123!", "Password must not be stored in plain text"
  assert verify_password("Secret123!", hashed) is True
  assert verify_password("WrongPass", hashed) is False
  print("[PASS] Password hashing & verification")

  # prepare user
  test_user = "test_doctor_user"
  test_pass = "DocPass123!"
  delete_user(test_user)
  created = create_user(test_user, test_pass, "doctor")
  assert created is True, "Test user should be created"

  # 2. test user not found 
  assert login("non_existent_user_xyz", "1234") is None
  print("[PASS] Non-existent user returns None")

  # 3. correct log in 
  user_data = login(test_user, test_pass)
  assert isinstance(user_data, dict), "Valid login must return a dict"
  assert user_data["username"] == test_user
  assert user_data["role"] == "doctor"
  assert "id" in user_data
  print("[PASS] Valid login returns expected dict:", user_data)

  # 4. wrong password
  for attempt in range(1, 4):
    res = login(test_user, "WrongPassword")
    assert res is None, f"Failed attempt {attempt} must return None"
  print("[PASS] 3 failed attempts returned None")

  # closing counter
  locked_check = login(test_user, test_pass)
  assert locked_check is None, "Account must be locked after 3 failed attempts"
  print("[PASS] Account is locked after 3 failed attempts")

  # 5. (seed_demo_users)
  seed_demo_users()
  demo_login = login("demo_admin", "AdminPass123!")
  assert demo_login is not None and demo_login["role"] == "admin"
  print("[PASS] Demo users seeded and login verified")

  # delete
  delete_user(test_user)
  print("\nAll authentication tests passed!")


if __name__ == "__main__":
  run_tests()