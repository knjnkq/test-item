from flask import Blueprint, redirect, request, session, render_template
from utils import db
from utils import cache
od = Blueprint("order", __name__)

@od.route('/order/list')
def order_list():
    # 获取登录信息
    user_info = session.get("user_info")

    # 未登录跳转
    if not user_info:
        return redirect('/login')

    # 获取角色
    role = user_info.get("role", 0)
    
    # ================= 修复 SQL + 拼写错误 =================
    if role == 2:
        # 管理员：查询所有订单 + 关联用户表
        data_list = db.fetch_all("""
            SELECT 
                `order`.id,
                `order`.url,
                `order`.count,
                `order`.status,
                userinfo.real_name
            FROM `order` 
            LEFT JOIN userinfo ON `order`.user_id = userinfo.id
            ORDER BY `order`.id DESC
        """, [])
    elif role==1:
        # 普通用户：只查自己的订单
        user_id = user_info.get("id", 0)
        data_list = db.fetch_all("""
            SELECT 
                `order`.id,
                `order`.url,
                `order`.count,
                `order`.status,
                userinfo.real_name
            FROM `order` 
            LEFT JOIN userinfo ON `order`.user_id = userinfo.id 
            WHERE `order`.user_id = %s
            ORDER BY `order`.id DESC
        """, [user_id])
    else:  # 其他角色（如 role=0）按客户处理或拒绝访问
    # 可以选择重定向到无权限页面
        return render_template("no_permission.html")
    
    # 传给模板
    status_dict = {
        1: {"text": "待执行", 'cls': "primary"},
        2: {"text": "正在执行", 'cls': "info"},
        3: {"text": "完成", "cls": "success"},
        4: {"text": "失败", "cls": "danger"},
    }
    print(data_list)
    return render_template("order_list.html", data_list=data_list, status_dict=status_dict, user_info=user_info)
    

@od.route('/order/create', methods=["GET", "POST"])
def order_create():
    # GET 请求：显示表单
    if request.method == "GET":
        user_info = session.get("user_info")
        return render_template('order_create.html', user_info=user_info)
    
    # POST 请求：处理表单提交
    url = request.form.get('url')
    count = request.form.get('count')
    user_info = session.get("user_info")
    
    # 验证用户是否登录
    if not user_info:
        return redirect('/login')
    
    # 验证数据是否完整
    if not url or not count:
        return render_template('order_create.html', 
                             user_info=user_info, 
                             error="请填写完整信息")
    
    # 准备参数 - 注意字段顺序要和 SQL 一致
    params = [url, count, user_info['id']]
    
    # 执行插入
    try:
        sql = "INSERT INTO `order` (url, count, user_id, status) VALUES (%s, %s, %s, 1)"
        order_id = db.insert(sql, params)  # ✅ insert 函数返回 lastrowid
        
        # 现在 order_id 有值了
        cache.push_queue(order_id)  # ✅ 正确使用  # 直接插入，不获取返回值
        return redirect('/order/list')
    except Exception as e:
        print(f"插入失败: {e}")
        
        return render_template('order_create.html', 
                             user_info=user_info, 
                             error="创建订单失败")
     
     
@od.route('/order/delete')
def delete_list():
    return "删除订单"