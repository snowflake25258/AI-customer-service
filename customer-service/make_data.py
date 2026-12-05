"""生成客服系统的示例数据：PDF 售后手册 + SQLite 订单库。"""

import sqlite3
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas

BASE = Path(r"D:\uv-homework\customer-service")
DATA = BASE / "data"
DATA.mkdir(parents=True, exist_ok=True)

# ---------------- 1. PDF：售后服务手册 ----------------
PDF = DATA / "售后服务手册.pdf"
pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

SECTIONS = [
    ("第一章 七天无理由退货", [
        "自签收之日起七天内，商品未拆封、不影响二次销售的，可以申请无理由退货。",
        "生鲜食品、定制商品、已拆封的贴身衣物与数字商品不适用无理由退货。",
        "退货需保留原包装、配件、赠品与发票，缺件将按实际情况扣除相应费用。",
        "无理由退货的往返运费由买家承担；若为商品质量问题，运费由商家承担。",
    ]),
    ("第二章 质量问题退换货", [
        "签收后十五天内出现非人为损坏的性能故障，可申请换货或全额退款。",
        "申请时需提供故障照片或视频，客服审核通过后安排上门取件或寄回。",
        "换货商品优先发出同型号新品；缺货时可选择等待补货或转为退款。",
        "人为损坏、进液、私自拆机不在保修范围内，但可提供付费维修。",
    ]),
    ("第三章 保修与维修", [
        "整机保修一年，主要部件保修两年，电池保修六个月，以签收日期为准。",
        "保修期内非人为故障免费维修；超出保修期按零件成本加人工费收取。",
        "维修周期一般为三到七个工作日，节假日顺延，维修期间提供备用机服务。",
    ]),
    ("第四章 退款规则", [
        "退款申请审核通过后，原路退回至支付账户，通常一到三个工作日到账。",
        "使用优惠券的订单，退款金额按实付金额计算，优惠券不予退回。",
        "单笔退款金额超过五百元时，需要人工客服二次确认后方可执行。",
    ]),
    ("第五章 物流与配送", [
        "默认使用顺丰或京东物流，偏远地区可能转邮政，配送时效为二到五天。",
        "下单后二十四小时内发货，预售商品以商品页标注的发货时间为准。",
        "物流信息超过三天未更新，可联系客服发起查件，丢件全额赔付。",
    ]),
    ("第六章 发票与会员", [
        "支持开具电子普通发票与增值税专用发票，下单时备注即可。",
        "会员积分按实付金额一比一累计，积分可在下次购物时抵扣现金。",
        "plus 会员享受免费退换货运费与专属客服通道，有效期一年。",
    ]),
]

c = canvas.Canvas(str(PDF), pagesize=A4)
width, height = A4
c.setFont("STSong-Light", 11)
y = height - 50
for title, paras in SECTIONS:
    if y < 120:
        c.showPage()
        c.setFont("STSong-Light", 11)
        y = height - 50
    c.setFont("STSong-Light", 13)
    c.drawString(50, y, title)
    c.setFont("STSong-Light", 11)
    y -= 22
    for para in paras:
        line = ""
        for ch in para:
            if width - 100 < c.stringWidth(line + ch, "STSong-Light", 11):
                c.drawString(50, y, line)
                y -= 17
                line = ch
            else:
                line += ch
        if line:
            c.drawString(50, y, line)
            y -= 17
        y -= 4
    y -= 8
c.save()
print(f"已生成 PDF: {PDF} ({PDF.stat().st_size} 字节)")

# ---------------- 2. SQLite：订单库 ----------------
DB = DATA / "orders.db"
if DB.exists():
    DB.unlink()

conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.executescript("""
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    phone       TEXT,
    level       TEXT
);

CREATE TABLE orders (
    order_id    TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    product     TEXT NOT NULL,
    amount      REAL NOT NULL,
    status      TEXT NOT NULL,          -- 待发货 / 已发货 / 已签收 / 退款中 / 已退款
    created_at  TEXT NOT NULL,
    tracking_no TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
""")

customers = [
    ("C001", "张三", "13800138000", "plus"),
    ("C002", "李四", "13900139000", "normal"),
    ("C003", "王五", "13700137000", "normal"),
]
orders = [
    ("ORD2024001", "C001", "无线降噪耳机 Pro", 899.00, "已签收", "2024-11-18 10:22", "SF1234567890"),
    ("ORD2024002", "C001", "智能手环 5", 269.00, "已发货", "2024-12-01 09:10", "SF1234567891"),
    ("ORD2024003", "C002", "机械键盘 K8", 459.00, "已签收", "2024-11-25 16:40", "JD9876543210"),
    ("ORD2024004", "C002", "显示器 27 寸 2K", 1299.00, "退款中", "2024-11-30 11:05", "JD9876543211"),
    ("ORD2024005", "C003", "充电宝 20000mAh", 129.00, "已签收", "2024-12-02 20:15", "YT5555666677"),
]

cur.executemany("INSERT INTO customers VALUES (?,?,?,?)", customers)
cur.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", orders)
conn.commit()
conn.close()
print(f"已生成数据库: {DB} ({DB.stat().st_size} 字节)")
print("订单数:", len(orders), "客户数:", len(customers))
