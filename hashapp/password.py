import bcrypt

def password_hash(inpust_password):
    salt=bcrypt.gensalt(round=12)
    hashed_password=bcrypt.hashpw(inpust_password.encode('utf-8'),salt)
    return hashed_password.decode('utf-8')
