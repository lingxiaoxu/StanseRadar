# coding=utf-8
"""
Firestore 数据转换模块

将 StanseRadar 的报告数据转换为 Firestore 文档格式
"""

from datetime import datetime
from typing import Any, Dict, List, Optional


def convert_stats_to_keyword_groups(
    stats: List[Dict],
    rank_threshold: int = 3,
) -> List[Dict[str, Any]]:
    """
    将统计数据转换为关键词分组格式

    Args:
        stats: 统计结果列表
        rank_threshold: 排名高亮阈值

    Returns:
        关键词分组列表
    """
    keyword_groups = []

    for stat in stats:
        keyword = stat.get("keyword", "")
        word_group = stat.get("word_group", [keyword])
        titles = stat.get("titles", [])

        if not titles:
            continue

        news_items = []
        for title_data in titles:
            # 判断rank_class
            ranks = title_data.get("ranks", [0])
            min_rank = min(ranks) if ranks else 999
            rank_class = "rank-hot" if min_rank <= rank_threshold else "rank-normal"

            # 构建新闻项
            news_item = {
                "title": title_data.get("title", ""),
                "platform_id": title_data.get("id", ""),
                "platform_name": title_data.get("name", ""),
                "rank": min_rank,
                "url": title_data.get("url", ""),
                "mobile_url": title_data.get("mobile_url", ""),
                "first_crawl_time": title_data.get("first_time", ""),
                "last_crawl_time": title_data.get("last_time", ""),
                "crawl_count": title_data.get("count", 1),
                "is_new": title_data.get("is_new", False),
                "rank_display": f"#{min_rank}" if min_rank < 999 else "-",
                "rank_class": rank_class,
            }
            news_items.append(news_item)

        keyword_group = {
            "keyword": keyword,
            "match_count": len(titles),
            "word_group": word_group,
            "news_items": news_items,
        }
        keyword_groups.append(keyword_group)

    return keyword_groups


def convert_rss_items_to_firestore_format(
    rss_items: List[Dict],
    crawl_time: str,
) -> List[Dict[str, Any]]:
    """
    将RSS条目转换为Firestore格式

    Args:
        rss_items: RSS条目列表
        crawl_time: 抓取时间

    Returns:
        RSS feed分组列表
    """
    # 按feed_id分组
    feeds_dict: Dict[str, Dict] = {}

    for item in rss_items:
        feed_id = item.get("feed_id", "unknown")
        feed_name = item.get("feed_name", "Unknown Feed")

        if feed_id not in feeds_dict:
            feeds_dict[feed_id] = {
                "feed_id": feed_id,
                "feed_name": feed_name,
                "match_count": 0,
                "items": [],
            }

        # 转换单个RSS项
        rss_item = {
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "published_at": item.get("published_at", ""),  # ISO 8601字符串
            "published_at_string": item.get("published_at", ""),
            "summary": item.get("summary", ""),
            "author": item.get("author", ""),
            "crawl_time": item.get("crawl_time", crawl_time),
            "is_fresh": item.get("is_fresh", True),
            "age_days": item.get("age_days", 0),
            "is_new": item.get("is_new", False),
        }

        feeds_dict[feed_id]["items"].append(rss_item)
        feeds_dict[feed_id]["match_count"] += 1

    return list(feeds_dict.values())


def build_report_data_for_firestore(
    # 基础信息
    mode: str,
    display_mode: str,
    version: str,
    timezone: str,
    crawl_date: str,
    crawl_time: str,
    beijing_time: str,
    # 统计信息
    hotlist_total: int,
    hotlist_matched: int,
    hotlist_new: int,
    rss_total: int,
    rss_matched: int,
    rss_new: int,
    rss_filtered: int,
    platforms_total: int,
    platforms_success: int,
    platforms_failed: int,
    # 新闻数据
    keyword_groups: List[Dict],
    new_keyword_groups: List[Dict],
    rss_matched_items: List[Dict],
    rss_new_items: List[Dict],
    failed_platforms: List[Dict],
    # 邮件信息
    email_subject: str,
    email_from: str,
    email_to: List[str],
    report_type: str,
    # AI分析（可选）
    ai_analysis: Optional[Dict] = None,
    # 其他（可选）
    standalone_display: Optional[Dict] = None,
    update_info: Optional[Dict] = None,
) -> Dict[str, Any]:
    """
    构建完整的Firestore报告数据

    Returns:
        符合schema的报告数据字典
    """
    report_data = {
        # === 元数据 ===
        "metadata": {
            "version": version,
            "mode": mode,
            "display_mode": display_mode,
            "timezone": timezone,
        },

        # === 邮件信息 ===
        "email": {
            "subject": email_subject,
            "from_email": email_from,
            "from_name": "StanseRadar News",
            "to_emails": email_to,
            "report_type": report_type,
        },

        # === 时间信息 ===
        "time": {
            "crawl_date": crawl_date,
            "crawl_time": crawl_time,
            "beijing_time": beijing_time,
        },

        # === 统计概览 ===
        "statistics": {
            "hotlist": {
                "total": hotlist_total,
                "matched": hotlist_matched,
                "new": hotlist_new,
            },
            "rss": {
                "total": rss_total,
                "matched": rss_matched,
                "new": rss_new,
                "filtered": rss_filtered,
            },
            "platforms": {
                "total": platforms_total,
                "success": platforms_success,
                "failed": platforms_failed,
            },
            "combined": {
                "total": hotlist_total + rss_total,
                "matched": hotlist_matched + rss_matched,
                "new": hotlist_new + rss_new,
            },
        },

        # === 热榜新闻 ===
        "hotlist_news": {
            "keyword_groups": keyword_groups,
            "new_news_section": {
                "has_new": len(new_keyword_groups) > 0,
                "keyword_groups": new_keyword_groups,
            },
        },

        # === RSS 订阅数据 ===
        "rss_feeds": {
            "matched_items": rss_matched_items,
            "new_items": rss_new_items,
        },

        # === 失败的平台 ===
        "failed_platforms": failed_platforms,
    }

    # === AI 分析结果（可选）===
    if ai_analysis:
        report_data["ai_analysis"] = {
            "enabled": True,
            "provider": ai_analysis.get("provider", ""),
            "model": ai_analysis.get("model", ""),
            "push_mode": ai_analysis.get("push_mode", "both"),
            "result": {
                "success": ai_analysis.get("success", False),
                "error": ai_analysis.get("error", ""),
                "summary": ai_analysis.get("summary", ""),
                "keyword_analysis": ai_analysis.get("keyword_analysis", ""),
                "sentiment": ai_analysis.get("sentiment", ""),
                "cross_platform": ai_analysis.get("cross_platform", ""),
                "impact": ai_analysis.get("impact", ""),
                "signals": ai_analysis.get("signals", ""),
                "conclusion": ai_analysis.get("conclusion", ""),
                "raw_response": ai_analysis.get("raw_response", ""),
            },
            "statistics": {
                "total_news": ai_analysis.get("total_news", 0),
                "analyzed_news": ai_analysis.get("analyzed_news", 0),
                "max_news_limit": ai_analysis.get("max_news_limit", 0),
                "hotlist_count": ai_analysis.get("hotlist_count", 0),
                "rss_count": ai_analysis.get("rss_count", 0),
            },
        }
    else:
        report_data["ai_analysis"] = {
            "enabled": False,
            "provider": "",
            "model": "",
            "push_mode": "both",
            "result": {
                "success": False,
                "error": "",
                "summary": "",
                "keyword_analysis": "",
                "sentiment": "",
                "cross_platform": "",
                "impact": "",
                "signals": "",
                "conclusion": "",
                "raw_response": "",
            },
            "statistics": {
                "total_news": 0,
                "analyzed_news": 0,
                "max_news_limit": 0,
                "hotlist_count": 0,
                "rss_count": 0,
            },
        }

    # === 独立展示区（可选）===
    if standalone_display:
        report_data["standalone_display"] = standalone_display

    # === 版本更新信息（可选）===
    if update_info:
        report_data["update_info"] = {
            "has_update": True,
            "current_version": update_info.get("current_version", ""),
            "remote_version": update_info.get("remote_version", ""),
            "message": f"发现新版本 {update_info.get('remote_version', '')}, 当前版本 {update_info.get('current_version', '')}",
        }

    return report_data


def extract_report_data_from_context(
    ctx: Any,
    stats: List[Dict],
    new_stats: List[Dict],
    total_titles: int,
    failed_ids: List[str],
    id_to_name: Dict[str, str],
    rss_stats: Optional[List[Dict]] = None,
    rss_new_stats: Optional[List[Dict]] = None,
    rss_total: int = 0,
    rss_filtered: int = 0,
    ai_analysis: Optional[Any] = None,
    report_type: str = "实时当前榜单",
) -> Dict[str, Any]:
    """
    从应用上下文提取报告数据（便捷函数）

    Args:
        ctx: AppContext实例
        stats: 统计数据
        new_stats: 新增统计数据
        total_titles: 总标题数
        failed_ids: 失败的平台ID列表
        id_to_name: ID到名称的映射
        rss_stats: RSS统计数据
        rss_new_stats: RSS新增统计数据
        rss_total: RSS总数
        rss_filtered: RSS过滤数
        ai_analysis: AI分析结果
        report_type: 报告类型

    Returns:
        Firestore报告数据
    """
    from stanseradar import __version__

    # 获取当前时间
    now = ctx.get_time()
    crawl_date = now.strftime("%Y-%m-%d")
    crawl_time = now.strftime("%H:%M")
    beijing_time = now.strftime("%Y-%m-%d %H:%M:%S")

    # 转换关键词分组
    keyword_groups = convert_stats_to_keyword_groups(stats, ctx.rank_threshold)
    new_keyword_groups = convert_stats_to_keyword_groups(new_stats, ctx.rank_threshold)

    # 转换RSS数据
    rss_matched_items = []
    rss_new_items = []
    if rss_stats:
        rss_matched_items = convert_rss_items_to_firestore_format(rss_stats, crawl_time)
    if rss_new_stats:
        rss_new_items = convert_rss_items_to_firestore_format(rss_new_stats, crawl_time)

    # 失败平台
    failed_platforms = [
        {
            "platform_id": pid,
            "platform_name": id_to_name.get(pid, pid),
            "error": "抓取失败",
        }
        for pid in failed_ids
    ]

    # 邮件信息
    email_config = ctx.config.get("NOTIFICATION", {}).get("CHANNELS", {}).get("email", {})
    email_from = email_config.get("from", "") or ctx.config.get("EMAIL_FROM", "")
    email_to_str = email_config.get("to", "") or ctx.config.get("EMAIL_TO", "")
    email_to = [addr.strip() for addr in email_to_str.split(",") if addr.strip()]
    email_subject = f"StanseRadar 热点分析报告 - {report_type} - {now.strftime('%m月%d日 %H:%M')}"

    # AI分析数据
    ai_data = None
    if ai_analysis and hasattr(ai_analysis, "success") and ai_analysis.success:
        ai_data = {
            "provider": ctx.config.get("AI_ANALYSIS", {}).get("PROVIDER", "gemini"),
            "model": ctx.config.get("AI_ANALYSIS", {}).get("MODEL", ""),
            "push_mode": ctx.config.get("AI_ANALYSIS", {}).get("PUSH_MODE", "both"),
            "success": ai_analysis.success,
            "error": ai_analysis.error,
            "summary": ai_analysis.summary,
            "keyword_analysis": ai_analysis.keyword_analysis,
            "sentiment": ai_analysis.sentiment,
            "cross_platform": ai_analysis.cross_platform,
            "impact": ai_analysis.impact,
            "signals": ai_analysis.signals,
            "conclusion": ai_analysis.conclusion,
            "raw_response": ai_analysis.raw_response,
            "total_news": ai_analysis.total_news,
            "analyzed_news": ai_analysis.analyzed_news,
            "max_news_limit": ai_analysis.max_news_limit,
            "hotlist_count": ai_analysis.hotlist_count,
            "rss_count": ai_analysis.rss_count,
        }

    # 构建完整报告
    return build_report_data_for_firestore(
        mode=ctx.config["REPORT_MODE"],
        display_mode=ctx.config.get("DISPLAY_MODE", "keyword"),
        version=__version__,
        timezone=ctx.config.get("TIMEZONE", "Asia/Shanghai"),
        crawl_date=crawl_date,
        crawl_time=crawl_time,
        beijing_time=beijing_time,
        hotlist_total=total_titles,
        hotlist_matched=sum(len(s.get("titles", [])) for s in stats),
        hotlist_new=sum(len(s.get("titles", [])) for s in new_stats),
        rss_total=rss_total,
        rss_matched=len(rss_stats) if rss_stats else 0,
        rss_new=len(rss_new_stats) if rss_new_stats else 0,
        rss_filtered=rss_filtered,
        platforms_total=len(ctx.config["PLATFORMS"]),
        platforms_success=len(ctx.config["PLATFORMS"]) - len(failed_ids),
        platforms_failed=len(failed_ids),
        keyword_groups=keyword_groups,
        new_keyword_groups=new_keyword_groups,
        rss_matched_items=rss_matched_items,
        rss_new_items=rss_new_items,
        failed_platforms=failed_platforms,
        email_subject=email_subject,
        email_from=email_from,
        email_to=email_to,
        report_type=report_type,
        ai_analysis=ai_data,
    )
