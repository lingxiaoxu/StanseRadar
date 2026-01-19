# Firestore Collection Schema: news_stanseradar_china

## Collection 结构设计

### 文档ID规则
```
格式: {YYYY-MM-DD}_{HH-MM}
示例: 2026-01-18_15-01
```

### 顶层文档结构

```typescript
interface StanseRadarReport {
  // === 元数据 ===
  metadata: {
    doc_id: string;                    // "2026-01-18_15-01"
    created_at: Timestamp;             // Firestore Timestamp
    version: string;                   // "5.0.0"
    mode: "daily" | "current" | "incremental";
    display_mode: "keyword" | "platform";
    timezone: string;                  // "Asia/Shanghai"
    source_project: "gen-lang-client-0960644135";
  };

  // === 邮件信息 ===
  email: {
    subject: string;                   // "StanseRadar 热点分析报告 - 实时当前榜单 - 01月18日 15:01"
    from_email: string;                // "lxu912@gmail.com"
    from_name: string;                 // "StanseRadar News"
    to_emails: string[];               // ["lxu912@gmail.com", "caiy248@newschool.edu"]
    sent_at: Timestamp;                // 发送时间
    report_type: string;               // "实时当前榜单" | "当日汇总" | "实时增量"
  };

  // === 时间信息 ===
  time: {
    crawl_date: string;                // "2026-01-18"
    crawl_time: string;                // "15:01"
    generated_at: Timestamp;           // 报告生成时间
    beijing_time: string;              // "2026-01-18 15:01:23" (可读格式)
  };

  // === 统计概览 ===
  statistics: {
    hotlist: {
      total: number;                   // 254 (总新闻数)
      matched: number;                 // 48 (匹配关键词)
      new: number;                     // 5 (新增)
    };
    rss: {
      total: number;                   // 23
      matched: number;                 // 3
      new: number;                     // 1
      filtered: number;                // 2 (超过天数被过滤)
    };
    platforms: {
      total: number;                   // 11
      success: number;                 // 11
      failed: number;                  // 0
    };
    combined: {
      total: number;                   // 277 (hotlist.total + rss.total)
      matched: number;                 // 51 (hotlist.matched + rss.matched)
      new: number;                     // 6 (hotlist.new + rss.new)
    };
  };

  // === 热榜新闻（按关键词分组）===
  hotlist_news: {
    keyword_groups: Array<{
      keyword: string;                 // "美国"
      match_count: number;             // 15
      word_group: string[];            // ["美国", "美", "川普"]
      news_items: Array<{
        title: string;
        platform_id: string;           // "weibo"
        platform_name: string;         // "微博"
        rank: number;                  // 3
        url: string;
        mobile_url: string;
        first_crawl_time: string;      // "15:01"
        last_crawl_time: string;       // "15:01"
        crawl_count: number;           // 1
        is_new: boolean;
        rank_display: string;          // "#3"
        rank_class: string;            // "rank-hot" | "rank-normal"
      }>;
    }>;

    // 或按平台分组（取决于display_mode）
    platform_groups?: Array<{
      platform_id: string;
      platform_name: string;
      match_count: number;
      news_items: Array<NewsItem>;     // 同上
    }>;

    // 新增新闻区
    new_news_section: {
      has_new: boolean;
      keyword_groups: Array<KeywordGroup>;  // 同上
    };
  };

  // === RSS 订阅数据 ===
  rss_feeds: {
    matched_items: Array<{
      feed_id: string;                 // "hacker-news"
      feed_name: string;               // "Hacker News"
      match_count: number;             // 2
      items: Array<{
        title: string;
        url: string;
        published_at: Timestamp | null; // 发布时间
        published_at_string: string;   // ISO 8601字符串（便于查询）
        summary: string;
        author: string;
        crawl_time: string;            // "15:01"
        is_fresh: boolean;             // 是否在max_age_days内
        age_days: number;              // 文章年龄（天）
        is_new: boolean;               // 是否为新增
      }>;
    }>;

    new_items: Array<RSSFeedGroup>;    // 同上，新增RSS文章
  };

  // === AI 分析结果 ===
  ai_analysis: {
    enabled: boolean;
    provider: string;                  // "gemini" | "openai" | "deepseek"
    model: string;                     // "gemini-2.0-flash-exp"
    push_mode: string;                 // "both" | "only_analysis"

    result: {
      success: boolean;
      error: string;

      // AI分析内容
      summary: string;                 // 热点趋势概述
      keyword_analysis: string;        // 关键词热度分析
      sentiment: string;               // 情感倾向分析
      cross_platform: string;          // 跨平台关联
      impact: string;                  // 潜在影响评估
      signals: string;                 // 值得关注的信号
      conclusion: string;              // 总结与建议
      raw_response: string;            // 完整AI响应
    };

    statistics: {
      total_news: number;              // 52 (热榜+RSS)
      analyzed_news: number;           // 50 (实际分析)
      max_news_limit: number;          // 50 (配置上限)
      hotlist_count: number;           // 48
      rss_count: number;               // 4
    };
  };

  // === 独立展示区（可选）===
  standalone_display?: {
    enabled: boolean;
    platforms: Array<{
      platform_id: string;
      platform_name: string;
      max_items: number;
      items: Array<NewsItem>;          // 完整热榜
    }>;
    rss_feeds: Array<{
      feed_id: string;
      feed_name: string;
      max_items: number;
      items: Array<RSSItem>;           // 完整RSS
    }>;
  };

  // === 失败的平台 ===
  failed_platforms: Array<{
    platform_id: string;
    platform_name: string;
    error: string;
  }>;

  // === 版本更新信息（可选）===
  update_info?: {
    has_update: boolean;
    current_version: string;
    remote_version: string;
    message: string;
  };

  // === HTML内容（可选，用于前端直接展示）===
  html_content?: string;               // 完整的HTML邮件内容
}
```

## 索引配置

```javascript
// 推荐的复合索引
{
  collection: "news_stanseradar_china",
  fields: [
    { name: "metadata.created_at", order: "DESCENDING" },
    { name: "metadata.mode", order: "ASCENDING" }
  ]
}

// 单字段索引（自动创建）
- metadata.created_at (降序) - 按时间查询
- time.crawl_date (降序) - 按日期查询
- statistics.combined.total (降序) - 按新闻数量排序
- ai_analysis.enabled (等值) - 筛选是否有AI分析
```

## 查询示例

### 1. 获取最近10条报告
```typescript
db.collection('news_stanseradar_china')
  .orderBy('metadata.created_at', 'desc')
  .limit(10)
  .get()
```

### 2. 获取今天的所有报告
```typescript
const today = '2026-01-18';
db.collection('news_stanseradar_china')
  .where('time.crawl_date', '==', today)
  .orderBy('metadata.created_at', 'desc')
  .get()
```

### 3. 获取包含AI分析的报告
```typescript
db.collection('news_stanseradar_china')
  .where('ai_analysis.enabled', '==', true)
  .where('ai_analysis.result.success', '==', true)
  .orderBy('metadata.created_at', 'desc')
  .limit(20)
  .get()
```

### 4. 按新闻数量筛选重要报告
```typescript
db.collection('news_stanseradar_china')
  .where('statistics.combined.matched', '>=', 50)
  .orderBy('statistics.combined.matched', 'desc')
  .get()
```

### 5. 获取特定时间段的报告
```typescript
const startDate = admin.firestore.Timestamp.fromDate(new Date('2026-01-18T00:00:00+08:00'));
const endDate = admin.firestore.Timestamp.fromDate(new Date('2026-01-18T23:59:59+08:00'));

db.collection('news_stanseradar_china')
  .where('metadata.created_at', '>=', startDate)
  .where('metadata.created_at', '<=', endDate)
  .orderBy('metadata.created_at', 'desc')
  .get()
```

## 数据大小估算

### 单个文档大小估算
- 元数据：~0.5 KB
- 统计信息：~0.5 KB
- 热榜新闻（50条）：~25 KB
- RSS数据（25条）：~15 KB
- AI分析：~5 KB
- HTML内容（可选）：~50 KB

**总计：约 50-100 KB/文档**

### 每天存储量
- 4次/天（当前频率）× 100 KB = 400 KB/天
- 每月：~12 MB
- 每年：~144 MB

**完全在Firestore免费额度内（1 GB存储）**

## 安全规则

```firestore
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // news_stanseradar_china collection
    match /news_stanseradar_china/{document=**} {
      // 开发环境：允许所有读写
      allow read, write: if true;

      // 生产环境建议：只允许服务账号（Admin SDK）
      // allow read, write: if request.auth != null
      //                    && request.auth.token.firebase.sign_in_provider == 'custom';
    }

    // 其他所有collections：保持隔离
    match /{document=**} {
      allow read, write: if false;  // 拒绝stanseradar访问
    }
  }
}
```

## 数据保留策略

### 手动清理（可选）
```typescript
// 删除30天前的旧报告
const thirtyDaysAgo = admin.firestore.Timestamp.fromDate(
  new Date(Date.now() - 30 * 24 * 60 * 60 * 1000)
);

const oldReports = await db.collection('news_stanseradar_china')
  .where('metadata.created_at', '<', thirtyDaysAgo)
  .get();

const batch = db.batch();
oldReports.docs.forEach(doc => {
  batch.delete(doc.ref);
});
await batch.commit();
```

## 优化建议

### 1. 性能优化
- ✅ 使用document ID作为时间键，便于范围查询
- ✅ 关键字段添加索引
- ✅ 分页查询使用 `.limit()` 和 `.startAfter()`

### 2. 成本优化
- ✅ `html_content` 字段可选（节省50%存储）
- ✅ 定期清理旧数据（如保留90天）
- ✅ 读取时只获取必要字段（`.select()`）

### 3. 查询优化
- ✅ 常用查询组合创建复合索引
- ✅ 避免 `!=` 和 `not-in` 操作符
- ✅ 使用 `.where()` 缩小查询范围

## 迁移计划

### 阶段1：基础实现
1. 创建Firestore写入模块
2. 存储核心数据（元数据、统计、新闻）
3. 本地测试验证

### 阶段2：完整功能
1. 添加AI分析存储
2. 添加RSS数据存储
3. GCP部署测试

### 阶段3：优化增强
1. 添加HTML内容存储
2. 实现查询API
3. 添加数据清理任务
