from security.hashing import hash_password, verify_password

password="Vishal@123"

hashed=hash_password(password)

print(f"Original Password:",password)
print(f"Hasshed Password:", hashed)

print(f"Correct password:", verify_password(password, hashed))

print(f"Wrong Password:", verify_password("Wrong123",hashed))