# Django Blog（19-1 Blog / 19-5 Protected Blog）

用 Django 写的小博客：`BlogPost` 属于某个用户；首页按时间顺序公开列出所有帖子；
注册用户可以发新帖、编辑自己的帖子，编辑别人的帖子会返回 403。

## 环境

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS / Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

Python 3.12+（开发机用 Python 3.14.10 + Django 6.1.4）。

## 怎么用

```bash
python manage.py migrate
python manage.py loaddata demo      # 可选：恢复演示数据（3 个用户、4 篇帖子）
python manage.py createsuperuser    # 可选：自己建一个管理员
python manage.py runserver
```

打开 http://127.0.0.1:8000/，管理站在 http://127.0.0.1:8000/admin/。
测试：

```bash
python manage.py test
```

演示数据的账号（测试）：`admin / admin123456`（超级用户）、`alice / alice12345`、`bob / bob12345`。

## 页面与权限

| 地址 | 谁可以访问 | 做什么 |
| --- | --- | --- |
| `/` | 所有人 | 按 `date_added` 升序列出全部帖子；登录后自己的帖子显示 Edit |
| `/new/` | 注册用户 | 新建帖子，作者由服务端写成 `request.user` |
| `/edit/<id>/` | 只有作者 | 编辑帖子；其他登录用户 GET/POST 都返回 403，帖子不存在返回 404 |
| `/register/`、`/login/`、`/logout/` | 所有人 / 登录用户 | 注册、登录、退出（退出用 POST） |
| `/admin/` | 超级用户 | 管理 `BlogPost`，列表含 title、owner、date_added，可按 owner/时间筛选 |

## 数据

`blogs/fixtures/demo.json` 里有 3 个用户和 4 篇帖子：其中 2 篇是超级用户在 admin 站点发的，
另外 2 篇分别由 alice、bob 用 New post 表单发出。数据库是 SQLite 的 `db.sqlite3`，
不提交进仓库；空库执行 `migrate` 后再 `loaddata demo` 即可恢复演示状态。

## 目录

```text
manage.py
requirements.txt
Blog/                       settings.py、urls.py
blogs/                      models.py、forms.py、views.py、urls.py、admin.py、tests.py
  templates/blogs/          base.html、home.html、post_form.html、login.html、register.html、forbidden.html
  static/blogs/             style.css
  migrations/               0001_initial.py
  fixtures/demo.json        演示数据
report_Django.tex / .pdf    实验报告（XeLaTeX 编译）
figs/                      报告中的截图
```

GitHub 地址：`https://github.com/Xiao-szu/Django_project.git`
