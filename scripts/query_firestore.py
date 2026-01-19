#!/usr/bin/env python3
# coding=utf-8
"""
Firestore 查询脚本

用于验证和查询 news_stanseradar_china collection 中的数据
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stanseradar.storage.firestore_storage import create_firestore_storage
import json
from datetime import datetime, timedelta


def print_report_summary(report):
    """打印报告摘要"""
    print("\n" + "=" * 80)
    print(f"📄 报告ID: {report.get('_id', 'N/A')}")
    print(f"📅 创建时间: {report.get('time', {}).get('beijing_time', 'N/A')}")
    print(f"📊 模式: {report.get('metadata', {}).get('mode', 'N/A')}")
    print(f"📧 报告类型: {report.get('email', {}).get('report_type', 'N/A')}")

    stats = report.get('statistics', {})
    combined = stats.get('combined', {})
    print(f"\n📈 统计:")
    print(f"   总新闻: {combined.get('total', 0)} 条")
    print(f"   匹配: {combined.get('matched', 0)} 条")
    print(f"   新增: {combined.get('new', 0)} 条")

    hotlist = stats.get('hotlist', {})
    print(f"\n🔥 热榜:")
    print(f"   总数: {hotlist.get('total', 0)}")
    print(f"   匹配: {hotlist.get('matched', 0)}")
    print(f"   新增: {hotlist.get('new', 0)}")

    rss = stats.get('rss', {})
    print(f"\n📡 RSS:")
    print(f"   总数: {rss.get('total', 0)}")
    print(f"   匹配: {rss.get('matched', 0)}")
    print(f"   过滤: {rss.get('filtered', 0)}")

    ai = report.get('ai_analysis', {})
    if ai.get('enabled'):
        result = ai.get('result', {})
        if result.get('success'):
            print(f"\n🤖 AI分析: ✅ 成功")
            print(f"   模型: {ai.get('model', 'N/A')}")
            print(f"   分析了 {ai.get('statistics', {}).get('analyzed_news', 0)} 条新闻")
        else:
            print(f"\n🤖 AI分析: ❌ 失败 - {result.get('error', 'Unknown')}")

    print("=" * 80)


def main():
    """主函数"""
    print("🔍 连接到 Firestore...")
    storage = create_firestore_storage()

    if not storage.enabled:
        print("❌ Firestore未启用，退出")
        return

    while True:
        print("\n" + "=" * 80)
        print("📋 Firestore 查询菜单")
        print("=" * 80)
        print("1. 查看最近 10 条报告")
        print("2. 查看今天的报告")
        print("3. 查看指定日期的报告")
        print("4. 查看指定ID的报告")
        print("5. 查看报告详细JSON")
        print("6. 删除超过30天的旧报告")
        print("0. 退出")
        print("=" * 80)

        choice = input("\n请选择 (0-6): ").strip()

        if choice == "0":
            print("\n👋 再见！")
            break

        elif choice == "1":
            print("\n🔍 获取最近 10 条报告...")
            reports = storage.get_recent_reports(limit=10)

            if not reports:
                print("⚠️  没有找到报告")
            else:
                for i, report in enumerate(reports, 1):
                    print(f"\n[{i}]", end="")
                    print_report_summary(report)

        elif choice == "2":
            today = datetime.now().strftime("%Y-%m-%d")
            print(f"\n🔍 获取 {today} 的报告...")
            reports = storage.get_reports_by_date(today)

            if not reports:
                print(f"⚠️  今天还没有报告")
            else:
                for i, report in enumerate(reports, 1):
                    print(f"\n[{i}]", end="")
                    print_report_summary(report)

        elif choice == "3":
            date_str = input("\n请输入日期 (格式: YYYY-MM-DD): ").strip()
            print(f"\n🔍 获取 {date_str} 的报告...")
            reports = storage.get_reports_by_date(date_str)

            if not reports:
                print(f"⚠️  {date_str} 没有报告")
            else:
                for i, report in enumerate(reports, 1):
                    print(f"\n[{i}]", end="")
                    print_report_summary(report)

        elif choice == "4":
            doc_id = input("\n请输入报告ID (格式: YYYY-MM-DD_HH-MM): ").strip()
            print(f"\n🔍 获取报告 {doc_id}...")
            report = storage.get_report_by_id(doc_id)

            if not report:
                print(f"⚠️  报告不存在: {doc_id}")
            else:
                print_report_summary(report)

        elif choice == "5":
            doc_id = input("\n请输入报告ID (格式: YYYY-MM-DD_HH-MM): ").strip()
            print(f"\n🔍 获取报告 {doc_id}...")
            report = storage.get_report_by_id(doc_id)

            if not report:
                print(f"⚠️  报告不存在: {doc_id}")
            else:
                print("\n" + "=" * 80)
                print("📄 报告完整JSON")
                print("=" * 80)
                print(json.dumps(report, indent=2, ensure_ascii=False, default=str))

        elif choice == "6":
            confirm = input("\n⚠️  确定要删除超过30天的旧报告吗？(yes/no): ").strip().lower()
            if confirm == "yes":
                print("\n🗑️  删除旧报告...")
                count = storage.delete_old_reports(days=30)
                print(f"✅ 已删除 {count} 条旧报告")
            else:
                print("❌ 已取消")

        else:
            print("❌ 无效选择，请重新输入")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 再见！")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
