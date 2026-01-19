# coding=utf-8
"""
Firestore 存储模块

将StanseRadar报告数据存储到Firebase Firestore
跨项目访问：gen-lang-client-0960644135 -> stanseproject
Collection: news_stanseradar_china
"""

import os
from datetime import datetime
from typing import Any, Dict, List, Optional

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    HAS_FIREBASE = True
except ImportError:
    HAS_FIREBASE = False
    firebase_admin = None
    credentials = None
    firestore = None


class FirestoreStorage:
    """Firestore 存储管理器"""

    def __init__(
        self,
        project_id: str = "stanseproject",
        collection_name: str = "news_stanseradar_china",
        enabled: bool = True,
    ):
        """
        初始化 Firestore 存储

        Args:
            project_id: Firebase项目ID（默认：stanseproject）
            collection_name: Collection名称
            enabled: 是否启用Firestore存储
        """
        if not HAS_FIREBASE:
            print("⚠️  未安装 firebase-admin，Firestore存储功能已禁用")
            print("   安装: pip install firebase-admin")
            self.enabled = False
            return

        self.project_id = project_id
        self.collection_name = collection_name
        self.enabled = enabled
        self.db = None

        if enabled:
            self._init_firestore()

    def _init_firestore(self) -> None:
        """初始化 Firestore 连接"""
        try:
            # 检查是否已初始化
            if not firebase_admin._apps:
                # 使用 Application Default Credentials (ADC)
                # Cloud Run 会自动使用服务账号凭证
                firebase_admin.initialize_app(
                    options={"projectId": self.project_id}
                )
                print(f"✅ Firebase Admin SDK 已初始化 (项目: {self.project_id})")
            else:
                print(f"✅ Firebase Admin SDK 已存在，复用连接")

            self.db = firestore.client()
            print(f"✅ Firestore 客户端已连接 (Collection: {self.collection_name})")

        except Exception as e:
            print(f"❌ Firestore 初始化失败: {e}")
            print(f"   请确保已配置IAM权限: roles/datastore.user")
            self.enabled = False
            self.db = None

    def save_report(
        self,
        report_data: Dict[str, Any],
        html_content: Optional[str] = None,
    ) -> bool:
        """
        保存报告到 Firestore

        Args:
            report_data: 报告数据字典
            html_content: HTML邮件内容（可选）

        Returns:
            bool: 是否保存成功
        """
        if not self.enabled or not self.db:
            print("⚠️  Firestore存储未启用，跳过保存")
            return False

        try:
            # 生成文档ID: 2026-01-18_15-01
            doc_id = self._generate_doc_id(report_data)

            # 构建Firestore文档
            firestore_doc = self._build_firestore_document(report_data, html_content)

            # 保存到Firestore
            collection_ref = self.db.collection(self.collection_name)
            doc_ref = collection_ref.document(doc_id)

            doc_ref.set(firestore_doc, merge=True)

            print(f"✅ 报告已保存到 Firestore: {self.collection_name}/{doc_id}")
            print(f"   📊 统计: {firestore_doc['statistics']['combined']['total']} 条新闻")
            print(f"   🔗 查看: https://console.firebase.google.com/project/{self.project_id}/firestore")

            return True

        except Exception as e:
            print(f"❌ Firestore保存失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _generate_doc_id(self, report_data: Dict[str, Any]) -> str:
        """
        生成文档ID

        格式: YYYY-MM-DD_HH-MM
        示例: 2026-01-18_15-01
        """
        crawl_date = report_data.get("time", {}).get("crawl_date", "")
        crawl_time = report_data.get("time", {}).get("crawl_time", "")

        if crawl_date and crawl_time:
            # 将 "15:01" 转换为 "15-01"
            time_part = crawl_time.replace(":", "-")
            return f"{crawl_date}_{time_part}"
        else:
            # 回退：使用当前时间
            now = datetime.now()
            return now.strftime("%Y-%m-%d_%H-%M")

    def _build_firestore_document(
        self,
        report_data: Dict[str, Any],
        html_content: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        构建 Firestore 文档结构

        Args:
            report_data: 原始报告数据
            html_content: HTML内容

        Returns:
            符合schema的Firestore文档
        """
        # 获取当前时间戳
        now = firestore.SERVER_TIMESTAMP

        # 构建文档
        doc = {
            # === 元数据 ===
            "metadata": {
                "doc_id": self._generate_doc_id(report_data),
                "created_at": now,
                "version": report_data.get("metadata", {}).get("version", "5.0.0"),
                "mode": report_data.get("metadata", {}).get("mode", "current"),
                "display_mode": report_data.get("metadata", {}).get("display_mode", "keyword"),
                "timezone": report_data.get("metadata", {}).get("timezone", "Asia/Shanghai"),
                "source_project": "gen-lang-client-0960644135",
            },

            # === 邮件信息 ===
            "email": {
                "subject": report_data.get("email", {}).get("subject", ""),
                "from_email": report_data.get("email", {}).get("from_email", ""),
                "from_name": report_data.get("email", {}).get("from_name", "StanseRadar News"),
                "to_emails": report_data.get("email", {}).get("to_emails", []),
                "sent_at": now,
                "report_type": report_data.get("email", {}).get("report_type", ""),
            },

            # === 时间信息 ===
            "time": {
                "crawl_date": report_data.get("time", {}).get("crawl_date", ""),
                "crawl_time": report_data.get("time", {}).get("crawl_time", ""),
                "generated_at": now,
                "beijing_time": report_data.get("time", {}).get("beijing_time", ""),
            },

            # === 统计概览 ===
            "statistics": report_data.get("statistics", {
                "hotlist": {"total": 0, "matched": 0, "new": 0},
                "rss": {"total": 0, "matched": 0, "new": 0, "filtered": 0},
                "platforms": {"total": 0, "success": 0, "failed": 0},
                "combined": {"total": 0, "matched": 0, "new": 0},
            }),

            # === 热榜新闻 ===
            "hotlist_news": report_data.get("hotlist_news", {
                "keyword_groups": [],
                "new_news_section": {"has_new": False, "keyword_groups": []},
            }),

            # === RSS 订阅数据 ===
            "rss_feeds": report_data.get("rss_feeds", {
                "matched_items": [],
                "new_items": [],
            }),

            # === AI 分析结果 ===
            "ai_analysis": report_data.get("ai_analysis", {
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
            }),

            # === 失败的平台 ===
            "failed_platforms": report_data.get("failed_platforms", []),
        }

        # === 独立展示区（可选）===
        if report_data.get("standalone_display"):
            doc["standalone_display"] = report_data["standalone_display"]

        # === 版本更新信息（可选）===
        if report_data.get("update_info"):
            doc["update_info"] = report_data["update_info"]

        # === HTML内容（可选）===
        if html_content:
            # 限制大小：最多存储前100KB
            max_html_size = 100 * 1024  # 100KB
            if len(html_content) > max_html_size:
                print(f"⚠️  HTML内容过大 ({len(html_content)} bytes)，截断到 {max_html_size} bytes")
                doc["html_content"] = html_content[:max_html_size]
                doc["html_truncated"] = True
            else:
                doc["html_content"] = html_content
                doc["html_truncated"] = False

        return doc

    def get_recent_reports(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取最近的报告

        Args:
            limit: 返回数量

        Returns:
            报告列表
        """
        if not self.enabled or not self.db:
            return []

        try:
            collection_ref = self.db.collection(self.collection_name)
            query = collection_ref.order_by(
                "metadata.created_at",
                direction=firestore.Query.DESCENDING
            ).limit(limit)

            docs = query.stream()
            reports = []

            for doc in docs:
                report = doc.to_dict()
                report["_id"] = doc.id
                reports.append(report)

            print(f"✅ 获取到 {len(reports)} 条最近报告")
            return reports

        except Exception as e:
            print(f"❌ 查询Firestore失败: {e}")
            return []

    def get_report_by_id(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        根据ID获取报告

        Args:
            doc_id: 文档ID (例如: "2026-01-18_15-01")

        Returns:
            报告数据 或 None
        """
        if not self.enabled or not self.db:
            return None

        try:
            doc_ref = self.db.collection(self.collection_name).document(doc_id)
            doc = doc_ref.get()

            if doc.exists:
                report = doc.to_dict()
                report["_id"] = doc.id
                return report
            else:
                print(f"⚠️  报告不存在: {doc_id}")
                return None

        except Exception as e:
            print(f"❌ 获取报告失败: {e}")
            return None

    def get_reports_by_date(self, date: str) -> List[Dict[str, Any]]:
        """
        获取指定日期的所有报告

        Args:
            date: 日期字符串 (例如: "2026-01-18")

        Returns:
            报告列表
        """
        if not self.enabled or not self.db:
            return []

        try:
            collection_ref = self.db.collection(self.collection_name)
            query = collection_ref.where("time.crawl_date", "==", date).order_by(
                "metadata.created_at",
                direction=firestore.Query.DESCENDING
            )

            docs = query.stream()
            reports = []

            for doc in docs:
                report = doc.to_dict()
                report["_id"] = doc.id
                reports.append(report)

            print(f"✅ 获取到 {date} 的 {len(reports)} 条报告")
            return reports

        except Exception as e:
            print(f"❌ 查询Firestore失败: {e}")
            return []

    def delete_old_reports(self, days: int = 30) -> int:
        """
        删除指定天数之前的旧报告

        Args:
            days: 保留天数

        Returns:
            删除的文档数量
        """
        if not self.enabled or not self.db:
            return 0

        try:
            from datetime import timedelta

            cutoff_date = datetime.now() - timedelta(days=days)
            cutoff_timestamp = firestore.Timestamp.from_datetime(cutoff_date)

            collection_ref = self.db.collection(self.collection_name)
            query = collection_ref.where("metadata.created_at", "<", cutoff_timestamp)

            docs = query.stream()
            deleted_count = 0

            # 批量删除（每批最多500个）
            batch = self.db.batch()
            batch_count = 0

            for doc in docs:
                batch.delete(doc.reference)
                batch_count += 1
                deleted_count += 1

                if batch_count >= 500:
                    batch.commit()
                    batch = self.db.batch()
                    batch_count = 0

            # 提交剩余的
            if batch_count > 0:
                batch.commit()

            print(f"✅ 已删除 {deleted_count} 条超过 {days} 天的旧报告")
            return deleted_count

        except Exception as e:
            print(f"❌ 删除旧报告失败: {e}")
            return 0


def create_firestore_storage(
    enabled: bool = None,
    project_id: str = None,
    collection_name: str = None,
) -> FirestoreStorage:
    """
    创建 Firestore 存储实例（工厂函数）

    Args:
        enabled: 是否启用（从环境变量或配置读取）
        project_id: Firebase项目ID（默认：stanseproject）
        collection_name: Collection名称（默认：news_stanseradar_china）

    Returns:
        FirestoreStorage 实例
    """
    # 从环境变量读取配置
    if enabled is None:
        enabled = os.environ.get("FIRESTORE_ENABLED", "true").lower() == "true"

    if project_id is None:
        project_id = os.environ.get("FIRESTORE_PROJECT_ID", "stanseproject")

    if collection_name is None:
        collection_name = os.environ.get("FIRESTORE_COLLECTION", "news_stanseradar_china")

    return FirestoreStorage(
        project_id=project_id,
        collection_name=collection_name,
        enabled=enabled,
    )
