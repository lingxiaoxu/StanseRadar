# StanseRadar 文档中心

**项目**: StanseRadar v5.0.0
**最后更新**: 2026-01-19

---

## 📚 文档列表

### 部署相关

| 文档 | 说明 | 状态 |
|------|------|------|
| [01-GCP-Deployment-Guide.md](01-GCP-Deployment-Guide.md) | GCP部署指南（快速开始、管理命令） | ✅ 完整 |
| [02-Deployment-Complete.md](02-Deployment-Complete.md) | 部署完成报告（架构、性能、成本） | ✅ 完整 |

### Firestore 集成

| 文档 | 说明 | 状态 |
|------|------|------|
| [03-Firestore-Integration.md](03-Firestore-Integration.md) | Firestore集成完成报告 | ✅ 完整 |
| [04-Firestore-Schema.md](04-Firestore-Schema.md) | Collection数据结构设计 | ✅ 完整 |
| [05-Cross-Project-Firestore-Access.md](05-Cross-Project-Firestore-Access.md) | 跨项目访问配置指南 | ✅ 完整 |

---

## 🎯 快速导航

### 我想...

#### 🚀 部署项目
→ [01-GCP-Deployment-Guide.md](01-GCP-Deployment-Guide.md)

#### 📊 查看部署状态
→ [02-Deployment-Complete.md](02-Deployment-Complete.md)

#### 🗄️ 了解数据存储
→ [03-Firestore-Integration.md](03-Firestore-Integration.md)
→ [04-Firestore-Schema.md](04-Firestore-Schema.md)

#### 🔐 配置跨项目访问
→ [05-Cross-Project-Firestore-Access.md](05-Cross-Project-Firestore-Access.md)

---

## 🏗️ 系统架构速览

```
StanseRadar (GCP)
├── Cloud Scheduler        → 定时触发 (每天4次)
├── Cloud Run Job          → 容器化运行
│   ├── 新闻抓取 (11平台)
│   ├── RSS订阅 (2源)
│   ├── AI分析 (Gemini)
│   ├── 邮件发送 (SendGrid)
│   └── Firestore存储
└── Firebase (stanseproject)
    └── Firestore
        └── news_stanseradar_china
            └── Documents (每次报告)
```

---

## ✅ 核心功能

- 🔄 **新闻抓取**: 11个中文热榜平台
- 📡 **RSS订阅**: Hacker News、阮一峰博客等
- 🤖 **AI分析**: Gemini 2.5 Flash 深度分析
- 📧 **邮件推送**: SendGrid API，双收件人
- 💾 **数据存储**: Firestore完整持久化
- ⏰ **定时运行**: 每天4次 (3am, 7am, 11am, 3pm)

---

## 💰 成本

| 服务 | 月成本 | 说明 |
|------|--------|------|
| GCP Cloud Run | $0 | 完全在免费额度内 |
| Firebase Firestore | $0 | 完全在免费额度内 |
| SendGrid API | $0 | 免费额度 |
| Gemini API | ~$0.02 | 约120次调用/月 |
| **总计** | **~$0.02/月** | 几乎免费 ✅ |

---

## 🔗 重要链接

### GCP Console
- [Cloud Run Jobs](https://console.cloud.google.com/run/jobs?project=gen-lang-client-0960644135)
- [Cloud Scheduler](https://console.cloud.google.com/cloudscheduler?project=gen-lang-client-0960644135)
- [Secret Manager](https://console.cloud.google.com/security/secret-manager?project=gen-lang-client-0960644135)
- [Logs](https://console.cloud.google.com/logs?project=gen-lang-client-0960644135)

### Firebase Console
- [Firestore Database](https://console.firebase.google.com/project/stanseproject/firestore)
- [Collection: news_stanseradar_china](https://console.firebase.google.com/project/stanseproject/firestore/databases/-default-/data/~2Fnews_stanseradar_china)

### 外部服务
- [SendGrid Activity Feed](https://app.sendgrid.com/email_activity)
- [SendGrid Sender Auth](https://app.sendgrid.com/settings/sender_auth/senders)

---

## 📞 支持

如有问题，请查看：
- [GitHub Issues](https://github.com/sansan0/StanseRadar/issues)
- [GCP Support](https://cloud.google.com/support)

---

**最后更新**: 2026-01-19
**维护者**: Claude Code
