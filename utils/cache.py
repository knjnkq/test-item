import redis
POOL=redis.ConnectionPool(host='127.0.0.1',port=6379,password='Wgj20060406',encoding='utf-8',max_connections=1000)
def push_queue():
    conn=redis.Redis(connection_pool=POOL)
    conn.lpush("DAY21_TASk_QUEUE",value)
    