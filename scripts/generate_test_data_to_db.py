#!/usr/bin/env python3
"""生成测试数据到实际数据库脚本"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from cashlog.models.db import Base
from cashlog.services.transaction_service import TransactionService

# 使用实际数据库文件
DATABASE_URL = "sqlite:///data/cashlog.db"

def create_test_data(db_session):
    """创建测试数据"""
    print("正在生成测试数据到实际数据库...")
    
    # 检查是否已有数据，如果有则先删除
    transactions = db_session.execute(text("SELECT * FROM transactions")).fetchall()
    if transactions:
        print("发现已有数据，先删除旧数据...")
        db_session.execute(text("DELETE FROM transactions"))
        db_session.commit()
    
    # 创建2023年12月的交易数据
    base_date = datetime(2023, 12, 1)
    
    # 收入交易
    TransactionService.create_transaction(db_session, {
        "amount": "5000.00",
        "category": "工资",
        "created_at": base_date.strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "1500.00",
        "category": "奖金",
        "created_at": (base_date + timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "800.00",
        "category": "投资收益",
        "created_at": (base_date + timedelta(days=15)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    # 支出交易
    TransactionService.create_transaction(db_session, {
        "amount": "-1200.00",
        "category": "餐饮",
        "created_at": (base_date + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "-800.00",
        "category": "交通",
        "created_at": (base_date + timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "-2500.00",
        "category": "购物",
        "created_at": (base_date + timedelta(days=8)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "-3000.00",
        "category": "房租",
        "created_at": (base_date + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "-500.00",
        "category": "娱乐",
        "created_at": (base_date + timedelta(days=12)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "-300.00",
        "category": "医疗",
        "created_at": (base_date + timedelta(days=18)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "-1000.00",
        "category": "教育",
        "created_at": (base_date + timedelta(days=20)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    # 创建2023年11月的交易数据用于环比计算
    base_date_nov = datetime(2023, 11, 1)
    TransactionService.create_transaction(db_session, {
        "amount": "4500.00",
        "category": "工资",
        "created_at": base_date_nov.strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "-1000.00",
        "category": "餐饮",
        "created_at": (base_date_nov + timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    TransactionService.create_transaction(db_session, {
        "amount": "-2500.00",
        "category": "房租",
        "created_at": (base_date_nov + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
    })
    
    db_session.commit()
    print("测试数据生成完成！")
    print("共生成13笔交易记录：")
    print("- 2023年12月：10笔交易（3笔收入，7笔支出）")
    print("- 2023年11月：3笔交易（1笔收入，2笔支出）")

def main():
    """主函数"""
    # 确保data目录存在
    os.makedirs('data', exist_ok=True)
    
    # 创建数据库引擎和会话
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = Session()
    
    try:
        create_test_data(db)
        print("\n测试数据已成功生成到数据库！")
        print("\n您可以运行以下命令查看报表：")
        print("1. 生成月度报表：uv run python main.py report monthly -m 2023-12")
        print("2. 生成Markdown格式报表：uv run python main.py report monthly -m 2023-12 --format markdown")
        print("3. 生成带环比的报表：uv run python main.py report monthly -m 2023-12 --chain")
        print("4. 生成带分类筛选的报表：uv run python main.py report monthly -m 2023-12 --category 工资 --category 餐饮")
        print("5. 生成带自定义字段的报表：uv run python main.py report monthly -m 2023-12 --fields amount category date")
        print("6. 生成周度报表：uv run python main.py report weekly -m 2023-12")
        print("7. 生成季度报表：uv run python main.py report quarterly -m 2023-12")
        
    except Exception as e:
        print(f"生成测试数据时出错：{e}")
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    main()