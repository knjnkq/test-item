import redis

# 创建 Redis 连接池
POOL = redis.ConnectionPool(
    host="127.0.0.1",
    port=6379,
    db=0,
    password=None,
    decode_responses=True
)

def list_iter(name):
    """迭代Redis列表中的所有元素"""
    conn = redis.Redis(connection_pool=POOL)
    total_count = conn.llen(name)
    for index in range(total_count):
        yield conn.lindex(name, index)

if __name__ == "__main__":
    # 遍历队列并打印
    for item in list_iter("DAY21_TASK_QUEUE"):
        print(item)