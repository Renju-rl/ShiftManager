from pwdlib import PasswordHash


password_hash = PasswordHash.recommended()


# Convert password into hash
def hash_password(password):

    return password_hash.hash(password)


# Check password
def verify_password(password, hashed_password):

    return password_hash.verify(password, hashed_password)