"""报表相关命令行接口"""
import click
from datetime import datetime, timedelta
from typing import Optional, List
from cashlog.models.db import get_db, init_db
from cashlog.services.report_service import ReportService
from cashlog.utils.formatter import Formatter


@click.group()
def report():
    """报表管理命令组"""
    pass


@report.command()
@click.option("-m", "--month", help="月份，格式：YYYY-MM，默认为当前月")
@click.option("--format", type=click.Choice(["text", "markdown"]), default="text", help="输出格式，默认为text")
@click.option("--chain", is_flag=True, help="计算环比数据")
@click.option("--category", multiple=True, help="分类筛选，支持多个分类")
def monthly(month: Optional[str], format: str, chain: bool, category: List[str]):
    """
    生成月度收支报表
    
    示例:
    cashlog report monthly  # 生成当前月报表
    cashlog report monthly -m 2023-10  # 生成指定月份报表
    cashlog report monthly --format markdown  # 生成Markdown格式报表
    cashlog report monthly --chain  # 生成带环比的报表
    """
    init_db()  # 确保数据库已初始化
    
    try:
        db = next(get_db())
        report_data = ReportService.generate_monthly_report(db, month, categories=list(category))
        
        # 计算环比
        if chain:
            # 为monthly report添加time_type、start_date和end_date字段以便calculate_chain_ratio使用
            report_data["time_type"] = "monthly"
            
            # 计算月份的开始和结束日期
            if month:
                year, month_num = map(int, month.split('-'))
            else:
                now = datetime.now()
                year, month_num = now.year, now.month
            
            # 计算月份的第一天和最后一天
            start_date = f"{year:04d}-{month_num:02d}-01"
            if month_num == 12:
                end_date = f"{year:04d}-{month_num:02d}-31"
            else:
                next_month = month_num + 1
                next_year = year if next_month <= 12 else year + 1
                next_month = next_month if next_month <= 12 else 1
                end_date = f"{next_year:04d}-{next_month:02d}-01"
                # 减去一天得到当前月的最后一天
                end_date_obj = datetime.strptime(end_date, "%Y-%m-%d") - timedelta(days=1)
                end_date = end_date_obj.strftime("%Y-%m-%d")
            
            report_data["start_date"] = start_date
            report_data["end_date"] = end_date
            report_data = ReportService.calculate_chain_ratio(db, report_data)
        
        formatted_report = ReportService.format_report(report_data, format)
        
        if not report_data["has_data"]:
            Formatter.print_info(f"{month or '当前月'} 暂无交易数据")
        
        # 打印报表
        from rich.console import Console
        console = Console()
        console.print(formatted_report)
        
    except ValueError as e:
        Formatter.print_error(str(e))
    except Exception as e:
        Formatter.print_error(f"生成报表失败: {str(e)}")


@report.command()
@click.option("--format", type=click.Choice(["text", "markdown"]), default="text", help="输出格式，默认为text")
@click.option("--chain", is_flag=True, help="计算环比数据")
@click.option("--category", multiple=True, help="分类筛选，支持多个分类")
@click.option("--fields", multiple=True, help="自定义字段，可选：amount, category, todo_id, date, description")
def daily(format: str, chain: bool, category: List[str], fields: List[str]):
    """
    生成日度收支报表
    
    示例:
    cashlog report daily  # 生成今日报表
    cashlog report daily --format markdown  # 生成Markdown格式报表
    cashlog report daily --chain  # 生成带环比的报表
    cashlog report daily --category 餐饮 --category 交通  # 筛选分类
    cashlog report daily --fields amount --fields category  # 自定义字段
    """
    init_db()  # 确保数据库已初始化
    
    try:
        db = next(get_db())
        report_data = ReportService.generate_report(
            db, time_type="daily", categories=list(category), fields=list(fields)
        )
        
        # 计算环比
        if chain:
            report_data = ReportService.calculate_chain_ratio(db, report_data)
        
        formatted_report = ReportService.format_report(report_data, format)
        
        if not report_data["has_data"]:
            Formatter.print_info("今日暂无交易数据")
        
        # 打印报表
        from rich.console import Console
        console = Console()
        console.print(formatted_report)
        
    except ValueError as e:
        Formatter.print_error(str(e))
    except Exception as e:
        Formatter.print_error(f"生成报表失败: {str(e)}")


@report.command()
@click.option("--format", type=click.Choice(["text", "markdown"]), default="text", help="输出格式，默认为text")
@click.option("--chain", is_flag=True, help="计算环比数据")
@click.option("--category", multiple=True, help="分类筛选，支持多个分类")
@click.option("--fields", multiple=True, help="自定义字段，可选：amount, category, todo_id, date, description")
def weekly(format: str, chain: bool, category: List[str], fields: List[str]):
    """
    生成周度收支报表
    
    示例:
    cashlog report weekly  # 生成本周报表
    cashlog report weekly --format markdown  # 生成Markdown格式报表
    cashlog report weekly --chain  # 生成带环比的报表
    cashlog report weekly --category 餐饮 --category 交通  # 筛选分类
    cashlog report weekly --fields amount --fields category  # 自定义字段
    """
    init_db()  # 确保数据库已初始化
    
    try:
        db = next(get_db())
        report_data = ReportService.generate_report(
            db, time_type="weekly", categories=list(category), fields=list(fields)
        )
        
        # 计算环比
        if chain:
            report_data = ReportService.calculate_chain_ratio(db, report_data)
        
        formatted_report = ReportService.format_report(report_data, format)
        
        if not report_data["has_data"]:
            Formatter.print_info("本周暂无交易数据")
        
        # 打印报表
        from rich.console import Console
        console = Console()
        console.print(formatted_report)
        
    except ValueError as e:
        Formatter.print_error(str(e))
    except Exception as e:
        Formatter.print_error(f"生成报表失败: {str(e)}")


@report.command()
@click.option("--format", type=click.Choice(["text", "markdown"]), default="text", help="输出格式，默认为text")
@click.option("--chain", is_flag=True, help="计算环比数据")
@click.option("--category", multiple=True, help="分类筛选，支持多个分类")
@click.option("--fields", multiple=True, help="自定义字段，可选：amount, category, todo_id, date, description")
def quarterly(format: str, chain: bool, category: List[str], fields: List[str]):
    """
    生成季度收支报表
    
    示例:
    cashlog report quarterly  # 生成本季度报表
    cashlog report quarterly --format markdown  # 生成Markdown格式报表
    cashlog report quarterly --chain  # 生成带环比的报表
    cashlog report quarterly --category 餐饮 --category 交通  # 筛选分类
    cashlog report quarterly --fields amount --fields category  # 自定义字段
    """
    init_db()  # 确保数据库已初始化
    
    try:
        db = next(get_db())
        report_data = ReportService.generate_report(
            db, time_type="quarterly", categories=list(category), fields=list(fields)
        )
        
        # 计算环比
        if chain:
            report_data = ReportService.calculate_chain_ratio(db, report_data)
        
        formatted_report = ReportService.format_report(report_data, format)
        
        if not report_data["has_data"]:
            Formatter.print_info("本季度暂无交易数据")
        
        # 打印报表
        from rich.console import Console
        console = Console()
        console.print(formatted_report)
        
    except ValueError as e:
        Formatter.print_error(str(e))
    except Exception as e:
        Formatter.print_error(f"生成报表失败: {str(e)}")


@report.command()
@click.option("-s", "--start", required=True, help="开始日期，格式：YYYY-MM-DD")
@click.option("-e", "--end", required=True, help="结束日期，格式：YYYY-MM-DD")
@click.option("--format", type=click.Choice(["text", "markdown"]), default="text", help="输出格式，默认为text")
@click.option("--chain", is_flag=True, help="计算环比数据")
@click.option("--category", multiple=True, help="分类筛选，支持多个分类")
@click.option("--fields", multiple=True, help="自定义字段，可选：amount, category, todo_id, date, description")
def custom(start: str, end: str, format: str, chain: bool, category: List[str], fields: List[str]):
    """
    生成自定义区间收支报表
    
    示例:
    cashlog report custom -s 2023-01-01 -e 2023-01-31  # 生成指定区间报表
    cashlog report custom -s 2023-01-01 -e 2023-01-31 --format markdown  # 生成Markdown格式报表
    cashlog report custom -s 2023-01-01 -e 2023-01-31 --chain  # 生成带环比的报表
    cashlog report custom -s 2023-01-01 -e 2023-01-31 --category 餐饮 --category 交通  # 筛选分类
    cashlog report custom -s 2023-01-01 -e 2023-01-31 --fields amount --fields category  # 自定义字段
    """
    init_db()  # 确保数据库已初始化
    
    try:
        db = next(get_db())
        report_data = ReportService.generate_report(
            db, time_type="custom", start_date=start, end_date=end,
            categories=list(category), fields=list(fields)
        )
        
        # 计算环比
        if chain:
            report_data = ReportService.calculate_chain_ratio(db, report_data)
        
        formatted_report = ReportService.format_report(report_data, format)
        
        if not report_data["has_data"]:
            Formatter.print_info(f"{start} 至 {end} 暂无交易数据")
        
        # 打印报表
        from rich.console import Console
        console = Console()
        console.print(formatted_report)
        
    except ValueError as e:
        Formatter.print_error(str(e))
    except Exception as e:
        Formatter.print_error(f"生成报表失败: {str(e)}")
