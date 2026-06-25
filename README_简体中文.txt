Telegram 记账机器人｜全新极简版

一、Railway 环境变量

BOT_TOKEN=你的BotFather Token
SUPER_ADMIN_IDS=你的Telegram数字ID
CURRENCY=NT$
DB_PATH=data/jizhang.db

二、常用指令

/income 姓名 金额
/expense 姓名 金额
/today
/list
/manage
/user 姓名
/delete 编号
/edit 编号 姓名 金额
/export
/backup
/myid
/admins

三、说明

1. 今日统计按北京时间 Asia/Shanghai 每天 00:00 重置。
2. 入款、出款、今日统计页面已经极简化。
3. 普通明细不显示编号、操作时间、操作员。
4. 删除和修改记录前，请使用 /manage 查看带编号明细。
5. 数据库默认保存到 data/jizhang.db。
