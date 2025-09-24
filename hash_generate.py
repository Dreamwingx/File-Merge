import bcrypt

password = b"123456"  # 注意必须是字节串
# 生成盐 salt
salt = bcrypt.gensalt(rounds=12)  # 12为cost参数，对应你提供的hash
# 生成哈希
hashed = bcrypt.hashpw(password, salt)

print(hashed.decode())
