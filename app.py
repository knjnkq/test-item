from app import create_app  # 按你实际导入路径

app = create_app()
from flask import Flask

# 指定静态文件夹和模板文件夹的路径
app = Flask(__name__, 
            static_folder='day21/static',      # 静态文件路径
            template_folder='day21/templates')  # 模板文件路径

# 其他代码保持不变...

if __name__ == '__main__':
    app.run(debug=True)  # 👈 必须在这里写 debug=True，才能看到错误！
