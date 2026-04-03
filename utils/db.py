import pymysql
# 最终正确写法（大小通吃，所有版本兼容）
# 最终正确写法（大小通吃，所有版本兼容）
from dbutils.pooled_db import PooledDB

POOL=PooledDB(
    creator=pymysql,
    maxconnections=10,
    mincached=2,
    maxcached=5,
    blocking=True,
    setsession=[],
    ping=0,
    host='127.0.0.1',port=3306,user='root',passwd='Wgj20060406',db='day21',charset='utf8'

)
def fetch_one(sql,params):
    conn=POOL.connection()
    cursor=conn.cursor(cursor=pymysql.cursors.DictCursor)
    cursor.execute(sql,params)
    result=cursor.fetchone()
    cursor.close()
    conn.close()
    return result

def fetch_all(sql,params):
    conn=POOL.connection()
    cursor=conn.cursor(cursor=pymysql.cursors.DictCursor)
    cursor.execute(sql,params)
    result=cursor.fetchall()
    cursor.close()
    conn.close()
    return result

def insert(sql,params):
    conn=POOL.connection()
    cursor=conn.cursor(cursor=pymysql.cursors.DictCursor)
    cursor.execute(sql,params)
    conn.commit()
    cursor.close()
    conn.close()
    return cursor.lastrowid
    
            