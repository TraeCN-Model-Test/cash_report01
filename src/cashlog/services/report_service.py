"""报表业务逻辑服务"""
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from cashlog.models.transaction import Transaction


class ReportService:
    """报表服务类"""

    @staticmethod
    def generate_monthly_report(db: Session, month: str = None, categories: List[str] = None) -> Dict[str, Any]:
        """
        生成月度收支报表

        Args:
            db: 数据库会话
            month: 月份，格式：YYYY-MM，默认为当前月
            categories: 分类列表，可选，用于筛选特定分类的交易

        Returns:
            报表数据，包含收入、支出、结余、分类统计等
        """
        # 如果未指定月份，使用当前月
        if not month:
            month = datetime.now().strftime("%Y-%m")

        # 验证月份格式
        try:
            if len(month) != 7 or month[4] != "-":
                raise ValueError("月份格式应为YYYY-MM")
            start_date = datetime.strptime(month + "-01", "%Y-%m-%d")
            # 计算下个月的第一天
            if start_date.month == 12:
                end_date = datetime.strptime(f"{start_date.year + 1}-01-01", "%Y-%m-%d")
            else:
                end_date = datetime.strptime(f"{start_date.year}-{start_date.month + 1:02d}-01", "%Y-%m-%d")
        except ValueError:
            raise ValueError("月份格式应为YYYY-MM")

        # 查询该月所有交易
        query = db.query(Transaction).filter(
            and_(Transaction.created_at >= start_date, Transaction.created_at < end_date)
        )
        
        # 如果指定了分类，添加分类筛选条件
        if categories:
            query = query.filter(Transaction.category.in_(categories))
        
        transactions = query.all()

        if not transactions:
            return {
                "month": month,
                "total_income": 0,
                "total_expense": 0,
                "balance": 0,
                "category_stats": {},
                "has_data": False
            }

        # 计算总收入和支出
        total_income = sum(t.amount for t in transactions if t.amount > 0)
        total_expense = -sum(t.amount for t in transactions if t.amount < 0)
        balance = total_income - total_expense

        # 按分类统计
        category_stats = {}
        for transaction in transactions:
            if transaction.category not in category_stats:
                category_stats[transaction.category] = {
                    "income": 0,
                    "expense": 0,
                    "count": 0
                }
            
            if transaction.amount > 0:
                category_stats[transaction.category]["income"] += transaction.amount
            else:
                category_stats[transaction.category]["expense"] += -transaction.amount
            category_stats[transaction.category]["count"] += 1

        # 计算分类占比
        for category, stats in category_stats.items():
            if total_income > 0:
                stats["income_percentage"] = (stats["income"] / total_income) * 100
            else:
                stats["income_percentage"] = 0
            if total_expense > 0:
                stats["expense_percentage"] = (stats["expense"] / total_expense) * 100
            else:
                stats["expense_percentage"] = 0

        return {
            "month": month,
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": balance,
            "category_stats": category_stats,
            "transaction_count": len(transactions),
            "has_data": True
        }

    @staticmethod
    def generate_report(db: Session, time_type: str = "monthly", 
                      start_date: str = None, end_date: str = None,
                      categories: List[str] = None, fields: List[str] = None) -> Dict[str, Any]:
        """
        生成多维度收支报表

        Args:
            db: 数据库会话
            time_type: 时间维度，可选：daily, weekly, monthly, quarterly, custom
            start_date: 开始日期，格式：YYYY-MM-DD
            end_date: 结束日期，格式：YYYY-MM-DD
            categories: 分类列表，可选
            fields: 自定义字段列表，可选

        Returns:
            报表数据，包含收入、支出、结余、分类统计等
        """
        # 验证时间维度
        valid_time_types = ["daily", "weekly", "monthly", "quarterly", "custom"]
        if time_type not in valid_time_types:
            raise ValueError(f"无效的时间维度: {time_type}，可选值: {', '.join(valid_time_types)}")

        # 确定日期范围
        if time_type == "custom":
            if not start_date or not end_date:
                raise ValueError("自定义区间需要同时指定开始日期和结束日期")
            
            # 验证日期格式
            try:
                start = datetime.strptime(start_date, "%Y-%m-%d")
                end = datetime.strptime(end_date, "%Y-%m-%d")
            except ValueError:
                raise ValueError("日期格式应为YYYY-MM-DD")
            
            if end < start:
                raise ValueError("结束日期不能早于开始日期")
        else:
            # 按时间维度确定日期范围
            if start_date and end_date:
                # 使用传入的日期范围
                try:
                    start = datetime.strptime(start_date, "%Y-%m-%d")
                    end = datetime.strptime(end_date, "%Y-%m-%d")
                except ValueError:
                    raise ValueError("日期格式应为YYYY-MM-DD")
                
                if end < start:
                    raise ValueError("结束日期不能早于开始日期")
            else:
                # 使用当前时间计算日期范围
                now = datetime.now()
                if time_type == "daily":
                    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
                    end = start + timedelta(days=1)
                elif time_type == "weekly":
                    # 周一作为一周的开始
                    start = now - timedelta(days=now.weekday())
                    start = start.replace(hour=0, minute=0, second=0, microsecond=0)
                    end = start + timedelta(days=7)
                elif time_type == "monthly":
                    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                    if start.month == 12:
                        end = start.replace(year=start.year + 1, month=1)
                    else:
                        end = start.replace(month=start.month + 1)
                elif time_type == "quarterly":
                    # 计算季度开始
                    quarter = (now.month - 1) // 3 + 1
                    start = now.replace(month=(quarter - 1) * 3 + 1, day=1, 
                                       hour=0, minute=0, second=0, microsecond=0)
                    # 计算季度结束
                    if quarter == 4:
                        end = start.replace(year=start.year + 1, month=1)
                    else:
                        end = start.replace(month=quarter * 3 + 1)
                
                start_date = start.strftime("%Y-%m-%d")
                end_date = end.strftime("%Y-%m-%d")

        # 构建查询条件
        query = db.query(Transaction).filter(
            and_(Transaction.created_at >= start, Transaction.created_at < end)
        )

        # 添加分类筛选
        if categories:
            query = query.filter(Transaction.category.in_(categories))

        transactions = query.all()

        if not transactions:
            return {
                "time_type": time_type,
                "start_date": start_date,
                "end_date": end_date,
                "total_income": 0,
                "total_expense": 0,
                "balance": 0,
                "category_stats": {},
                "transaction_count": 0,
                "has_data": False
            }

        # 计算总收入和支出
        total_income = sum(t.amount for t in transactions if t.amount > 0)
        total_expense = -sum(t.amount for t in transactions if t.amount < 0)
        balance = total_income - total_expense

        # 按分类统计
        category_stats = {}
        for transaction in transactions:
            if transaction.category not in category_stats:
                category_stats[transaction.category] = {
                    "income": 0,
                    "expense": 0,
                    "count": 0
                }
            
            if transaction.amount > 0:
                category_stats[transaction.category]["income"] += transaction.amount
            else:
                category_stats[transaction.category]["expense"] += -transaction.amount
            category_stats[transaction.category]["count"] += 1

        # 计算分类占比
        for category, stats in category_stats.items():
            if total_income > 0:
                stats["income_percentage"] = (stats["income"] / total_income) * 100
            else:
                stats["income_percentage"] = 0
            if total_expense > 0:
                stats["expense_percentage"] = (stats["expense"] / total_expense) * 100
            else:
                stats["expense_percentage"] = 0

        # 处理自定义字段
        if fields:
            # 验证字段有效性
            valid_fields = ["amount", "category", "todo_id", "date", "description"]
            invalid_fields = [f for f in fields if f not in valid_fields]
            if invalid_fields:
                raise ValueError(f"无效的字段: {', '.join(invalid_fields)}，可选值: {', '.join(valid_fields)}")
            
            # 构建自定义字段数据
            custom_data = []
            for transaction in transactions:
                row = {}
                for field in fields:
                    if field == "amount":
                        row[field] = transaction.amount
                    elif field == "category":
                        row[field] = transaction.category
                    elif field == "todo_id":
                        row[field] = transaction.todo_id
                    elif field == "date":
                        row[field] = transaction.created_at.strftime("%Y-%m-%d")
                    elif field == "description":
                        row[field] = transaction.description
                custom_data.append(row)
        else:
            custom_data = None

        return {
            "time_type": time_type,
            "start_date": start_date,
            "end_date": end_date,
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": balance,
            "category_stats": category_stats,
            "transaction_count": len(transactions),
            "custom_data": custom_data,
            "has_data": True
        }

    @staticmethod
    def calculate_chain_ratio(db: Session, current_report: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算环比数据

        Args:
            db: 数据库会话
            current_report: 当前报表数据

        Returns:
            包含环比数据的报表
        """
        if not current_report["has_data"]:
            return current_report

        time_type = current_report["time_type"]
        start_date = current_report["start_date"]
        end_date = current_report["end_date"]

        # 计算基准期的日期范围
        try:
            current_start = datetime.strptime(start_date, "%Y-%m-%d")
            current_end = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("日期格式错误")

        # 计算时间间隔
        time_delta = current_end - current_start

        # 计算基准期的开始和结束日期
        if time_type == "monthly":
            # 月度报表：减去一个月
            if current_start.month == 1:
                base_start = datetime(current_start.year - 1, 12, 1)
                base_end = datetime(current_start.year - 1, 12, 31)
            else:
                base_start = datetime(current_start.year, current_start.month - 1, 1)
                # 计算基准月的最后一天
                if current_start.month - 1 == 12:
                    base_end = datetime(current_start.year - 1, 12, 31)
                else:
                    base_end = datetime(current_start.year, current_start.month, 1) - timedelta(days=1)
        else:
            # 其他时间类型：减去当前时间间隔
            base_start = current_start - time_delta
            base_end = current_end - time_delta

        # 生成基准期报表
        base_report = ReportService.generate_report(
            db, time_type=time_type,
            start_date=base_start.strftime("%Y-%m-%d"),
            end_date=base_end.strftime("%Y-%m-%d")
        )

        # 计算环比
        chain_ratio = {}
        if base_report["has_data"]:
            # 计算总收入环比
            if base_report["total_income"] != 0:
                chain_ratio["income_ratio"] = (
                    (current_report["total_income"] - base_report["total_income"]) / 
                    base_report["total_income"] * 100
                )
            else:
                chain_ratio["income_ratio"] = float('inf') if current_report["total_income"] > 0 else 0
            
            # 计算总支出环比
            if base_report["total_expense"] != 0:
                chain_ratio["expense_ratio"] = (
                    (current_report["total_expense"] - base_report["total_expense"]) / 
                    base_report["total_expense"] * 100
                )
            else:
                chain_ratio["expense_ratio"] = float('inf') if current_report["total_expense"] > 0 else 0
            
            # 计算结余环比
            if base_report["balance"] != 0:
                chain_ratio["balance_ratio"] = (
                    (current_report["balance"] - base_report["balance"]) / 
                    base_report["balance"] * 100
                )
            else:
                chain_ratio["balance_ratio"] = float('inf') if current_report["balance"] > 0 else 0
            
            # 计算分类环比
            category_ratios = {}
            for category, current_stats in current_report["category_stats"].items():
                base_stats = base_report["category_stats"].get(category, {})
                
                # 计算收入环比
                if base_stats.get("income", 0) != 0:
                    income_ratio = (
                        (current_stats["income"] - base_stats.get("income", 0)) / 
                        base_stats["income"] * 100
                    )
                else:
                    income_ratio = float('inf') if current_stats["income"] > 0 else 0
                
                # 计算支出环比
                if base_stats.get("expense", 0) != 0:
                    expense_ratio = (
                        (current_stats["expense"] - base_stats.get("expense", 0)) / 
                        base_stats["expense"] * 100
                    )
                else:
                    expense_ratio = float('inf') if current_stats["expense"] > 0 else 0
                
                category_ratios[category] = {
                    "income_ratio": income_ratio,
                    "expense_ratio": expense_ratio
                }
            
            chain_ratio["category_ratios"] = category_ratios
        else:
            # 基准期无数据
            chain_ratio = {
                "income_ratio": None,
                "expense_ratio": None,
                "balance_ratio": None,
                "category_ratios": {}
            }

        # 添加环比数据到当前报表
        current_report["chain_ratio"] = chain_ratio
        current_report["base_period"] = {
            "start_date": base_start.strftime("%Y-%m-%d"),
            "end_date": base_end.strftime("%Y-%m-%d"),
            "total_income": base_report["total_income"],
            "total_expense": base_report["total_expense"],
            "balance": base_report["balance"]
        }

        return current_report

    @staticmethod
    def format_report(report_data: Dict[str, Any], format_type: str = "text") -> str:
        """
        格式化报表输出

        Args:
            report_data: 报表数据
            format_type: 输出格式，text 或 markdown

        Returns:
            格式化后的报表字符串
        """
        if not report_data["has_data"]:
            if format_type == "markdown":
                return f"# 收支报表\n\n暂无数据"
            else:
                return f"收支报表\n\n暂无数据"

        if format_type == "markdown":
            return ReportService._format_report_markdown(report_data)
        else:
            return ReportService._format_report_text(report_data)

    @staticmethod
    def _format_report_text(report_data: Dict[str, Any]) -> str:
        """格式化为文本格式"""
        lines = []
        
        # 标题
        time_type = report_data.get('time_type', 'monthly')
        if time_type == 'monthly' and 'month' in report_data:
            lines.append(f"{report_data['month']} 月度收支报表")
        else:
            start_date = report_data.get('start_date', '未知')
            end_date = report_data.get('end_date', '未知')
            lines.append(f"{start_date} 至 {end_date} 收支报表")
        
        lines.append("=" * 50)
        
        # 汇总信息
        lines.append(f"总收入: {report_data['total_income']:.2f}")
        lines.append(f"总支出: {report_data['total_expense']:.2f}")
        lines.append(f"结余: {report_data['balance']:.2f}")
        lines.append(f"交易笔数: {report_data['transaction_count']}")
        
        # 环比数据
        if 'chain_ratio' in report_data:
            lines.append("\n环比分析:")
            lines.append("-" * 50)
            
            chain_ratio = report_data['chain_ratio']
            if chain_ratio.get('income_ratio') is not None:
                ratio = chain_ratio['income_ratio']
                symbol = "+" if ratio > 0 else "-"
                lines.append(f"  收入环比: {symbol}{abs(ratio):.2f}%")
            
            if chain_ratio.get('expense_ratio') is not None:
                ratio = chain_ratio['expense_ratio']
                symbol = "+" if ratio > 0 else "-"
                lines.append(f"  支出环比: {symbol}{abs(ratio):.2f}%")
            
            if chain_ratio.get('balance_ratio') is not None:
                ratio = chain_ratio['balance_ratio']
                symbol = "+" if ratio > 0 else "-"
                lines.append(f"  结余环比: {symbol}{abs(ratio):.2f}%")
        
        # 分类统计
        lines.append("\n分类统计:")
        lines.append("-" * 50)

        for category, stats in sorted(
            report_data["category_stats"].items(),
            key=lambda x: x[1]["income"] + x[1]["expense"],
            reverse=True
        ):
            total = stats["income"] + stats["expense"]
            lines.append(f"{category}:")
            lines.append(f"  收入: {stats['income']:.2f} ({stats['income_percentage']:.1f}%)")
            lines.append(f"  支出: {stats['expense']:.2f} ({stats['expense_percentage']:.1f}%)")
            lines.append(f"  总金额: {total:.2f}")
            lines.append(f"  笔数: {stats['count']}")
            
            # 分类环比
            if 'chain_ratio' in report_data and 'category_ratios' in report_data['chain_ratio']:
                category_ratios = report_data['chain_ratio']['category_ratios']
                if category in category_ratios:
                    cat_ratio = category_ratios[category]
                    if cat_ratio.get('income_ratio') is not None:
                        ratio = cat_ratio['income_ratio']
                        symbol = "+" if ratio > 0 else "-"
                        lines.append(f"  收入环比: {symbol}{abs(ratio):.2f}%")
                    if cat_ratio.get('expense_ratio') is not None:
                        ratio = cat_ratio['expense_ratio']
                        symbol = "+" if ratio > 0 else "-"
                        lines.append(f"  支出环比: {symbol}{abs(ratio):.2f}%")
            
            lines.append("-" * 50)
        
        # 自定义字段数据
        if 'custom_data' in report_data and report_data['custom_data']:
            lines.append("\n自定义字段数据:")
            lines.append("-" * 50)
            
            custom_data = report_data['custom_data']
            if custom_data:
                # 获取所有字段
                fields = list(custom_data[0].keys())
                lines.append("  " + " | ".join(fields))
                lines.append("  " + "-" * 50)
                
                for row in custom_data:
                    values = [f"{row[field]:.2f}" if isinstance(row[field], (int, float)) else str(row[field]) for field in fields]
                    lines.append("  " + " | ".join(values))

        return "\n".join(lines)

    @staticmethod
    def _format_report_markdown(report_data: Dict[str, Any]) -> str:
        """格式化为Markdown格式"""
        lines = []
        
        # 标题
        time_type = report_data.get('time_type', 'monthly')
        if time_type == 'monthly' and 'month' in report_data:
            lines.append(f"# {report_data['month']} 月度收支报表")
        else:
            start_date = report_data.get('start_date', '未知')
            end_date = report_data.get('end_date', '未知')
            lines.append(f"# {start_date} 至 {end_date} 收支报表")
        
        lines.append("")
        
        # 汇总信息
        lines.append("## 汇总信息")
        lines.append("| 项目 | 金额 |")
        lines.append("|-----|------|")
        lines.append(f"| 总收入 | {report_data['total_income']:.2f} |")
        lines.append(f"| 总支出 | {report_data['total_expense']:.2f} |")
        lines.append(f"| 结余 | {report_data['balance']:.2f} |")
        lines.append(f"| 交易笔数 | {report_data['transaction_count']} |")
        lines.append("")

        # 环比数据
        if 'chain_ratio' in report_data:
            lines.append("## 环比分析")
            lines.append("| 项目 | 环比 |")
            lines.append("|-----|------|")
            
            chain_ratio = report_data['chain_ratio']
            if chain_ratio.get('income_ratio') is not None:
                ratio = chain_ratio['income_ratio']
                symbol = "+" if ratio > 0 else "-"
                lines.append(f"| 收入环比 | {symbol}{abs(ratio):.2f}% |")
            
            if chain_ratio.get('expense_ratio') is not None:
                ratio = chain_ratio['expense_ratio']
                symbol = "+" if ratio > 0 else "-"
                lines.append(f"| 支出环比 | {symbol}{abs(ratio):.2f}% |")
            
            if chain_ratio.get('balance_ratio') is not None:
                ratio = chain_ratio['balance_ratio']
                symbol = "+" if ratio > 0 else "-"
                lines.append(f"| 结余环比 | {symbol}{abs(ratio):.2f}% |")
            lines.append("")

        # 分类统计
        lines.append("## 分类统计")
        lines.append("| 分类 | 收入 | 收入占比 | 支出 | 支出占比 | 总金额 | 笔数 |")
        lines.append("|-----|------|---------|------|---------|-------|------|")

        for category, stats in sorted(
            report_data["category_stats"].items(),
            key=lambda x: x[1]["income"] + x[1]["expense"],
            reverse=True
        ):
            total = stats["income"] + stats["expense"]
            lines.append(
                f"| {category} | "
                f"{stats['income']:.2f} | "
                f"{stats['income_percentage']:.1f}% | "
                f"{stats['expense']:.2f} | "
                f"{stats['expense_percentage']:.1f}% | "
                f"{total:.2f} | "
                f"{stats['count']} |"
            )
        
        lines.append("")
        
        # 分类环比
        if 'chain_ratio' in report_data and 'category_ratios' in report_data['chain_ratio']:
            lines.append("## 分类环比分析")
            lines.append("| 分类 | 收入环比 | 支出环比 |")
            lines.append("|-----|---------|---------|")
            
            category_ratios = report_data['chain_ratio']['category_ratios']
            for category, cat_ratio in category_ratios.items():
                income_ratio = cat_ratio.get('income_ratio')
                expense_ratio = cat_ratio.get('expense_ratio')
                
                income_str = "-" if income_ratio is None else f"{'+' if income_ratio > 0 else '-'}{abs(income_ratio):.2f}%"
                expense_str = "-" if expense_ratio is None else f"{'+' if expense_ratio > 0 else '-'}{abs(expense_ratio):.2f}%"
                
                lines.append(f"| {category} | {income_str} | {expense_str} |")
            lines.append("")

        # 自定义字段数据
        if 'custom_data' in report_data and report_data['custom_data']:
            lines.append("## 自定义字段数据")
            custom_data = report_data['custom_data']
            if custom_data:
                # 获取所有字段
                fields = list(custom_data[0].keys())
                lines.append(f"| {' | '.join(fields)} |")
                lines.append(f"| {' | '.join(['---'] * len(fields))} |")
                
                for row in custom_data:
                    values = [f"{row[field]:.2f}" if isinstance(row[field], (int, float)) else str(row[field]) for field in fields]
                    lines.append(f"| {' | '.join(values)} |")

        return "\n".join(lines)
