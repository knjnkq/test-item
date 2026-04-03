import redis
import pymysql
import os
from dbutils.pooled_db import PooledDB

# MySQL 连接池
DB_POOL = PooledDB(
    creator=pymysql,
    maxconnections=10,
    mincached=2,
    maxcached=5,
    blocking=True,
    setsession=[],
    ping=0,
    host='127.0.0.1',
    port=3306,
    user='root',
    passwd='Wgj20060406',
    db='day21',
    charset='utf8'
)

# Redis 客户端
redis_client = redis.Redis(
    host="127.0.0.1",
    port=6379,
    db=0,
    password=None,
    decode_responses=True
)

# MySQL 查询函数
def fetch_all(sql, params=None):
    """执行查询并返回所有结果"""
    if params is None:
        params = []
    conn = None
    try:
        conn = DB_POOL.connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute(sql, params)
        res = cursor.fetchall()
        cursor.close()
        return res
    except Exception as e:
        print("MySQL错误：", e)
        return []
    finally:
        if conn:
            conn.close()

def fetch_one(sql, params=None):
    """执行查询并返回一条结果"""
    if params is None:
        params = []
    conn = None
    try:
        conn = DB_POOL.connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute(sql, params)
        res = cursor.fetchone()
        cursor.close()
        return res
    except Exception as e:
        print("MySQL错误：", e)
        return None
    finally:
        if conn:
            conn.close()

# Redis 队列操作
def pop_queue():
    """从Redis队列中弹出数据（阻塞式）"""
    try:
        data = redis_client.brpop("DAY21_TASK_QUEUE", timeout=5)
        if data:
            return data[1]
    except Exception as e:
        print("Redis错误：", e)
    return None

def push_queue(order_id):
    """向Redis队列推送数据"""
    try:
        redis_client.lpush("DAY21_TASK_QUEUE", order_id)
        return True
    except Exception as e:
        print("Redis错误：", e)
        return False

def get_queue_length():
    """获取队列长度"""
    try:
        return redis_client.llen("DAY21_TASK_QUEUE")
    except Exception as e:
        print("Redis错误：", e)
        return 0

# 订单处理
def process_order(order_id):
    """处理订单"""
    print(f"处理订单ID：{order_id}")
    
    # 查询订单详情
    sql = "SELECT * FROM `order` WHERE id = %s"
    order_details = fetch_one(sql, (order_id,))
    
    if order_details:
        print(f"订单详情：{order_details}")
        # 这里添加订单处理逻辑
        return True
    else:
        print(f"订单ID {order_id} 不存在")
        return False

# 批量加载订单到队列
def load_orders_to_queue():
    """将待处理订单加载到Redis队列"""
    sql = "SELECT * FROM `order` WHERE status = 1"
    orders = fetch_all(sql)
    
    if orders:
        print(f"找到 {len(orders)} 个待处理订单")
        for order in orders:
            order_id = order['id']
            push_queue(order_id)
            print(f"订单 {order_id} 已推入队列")
        print(f"队列当前长度：{get_queue_length()}")
    else:
        print("没有待处理订单")

# 主程序
def run():
    """主程序循环"""
    print("启动订单处理程序...")
    print(f"当前队列长度：{get_queue_length()}")
    
    try:
        while True:
            order_id = pop_queue()
            
            if order_id:
                print(f"弹出订单ID：{order_id}")
                process_order(order_id)
            # 超时时静默等待
                
    except KeyboardInterrupt:
        print("\n程序被用户中断，正在退出...")
    except Exception as e:
        print(f"程序异常：{e}")
    finally:
        print("程序已退出")

if __name__ == "__main__":
    # 可选：先加载订单到队列
    # load_orders_to_queue()
    
    # 开始处理订单
    run()