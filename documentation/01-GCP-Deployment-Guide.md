# StanseRadar - GCP 部署指南

> 本文档整合自 README-GCP.md 和 DEPLOYMENT-SUMMARY.md

**文档版本**: v1.0
**最后更新**: 2026-01-19
**状态**: ✅ 生产环境运行中

---

## 📋 目录

- [部署方案对比](#部署方案对比)
- [方案1: Cloud Run + Scheduler（推荐）](#方案1-cloud-run--scheduler推荐)
- [快速部署](#快速部署)
- [管理操作](#管理操作)
- [成本估算](#成本估算)

---

## 部署方案对比

| 方案 | 月成本 | 复杂度 | 推荐度 | 适用场景 |
|------|--------|--------|--------|---------|
| **Cloud Run + Scheduler** | ~$0 | ⭐⭐ | ⭐⭐⭐⭐⭐ | 定时任务、按需运行、无状态应用 |
| **Compute Engine (e2-micro)** | 免费/$6-7 | ⭐⭐⭐ | ⭐⭐⭐⭐ | 持久化需求、完全控制、长期运行 |

---

## 方案1: Cloud Run + Scheduler（推荐）

### ✨ 优势

- ✅ **按使用量付费**：只在运行时收费，空闲时几乎免费
- ✅ **完全托管**：无需管理服务器，自动扩缩容
- ✅ **快速部署**：支持 Docker 镜像，一键部署
- ✅ **配合 Cloud Scheduler**：实现精确的定时任务
- ✅ **免费额度**：每月 200 万次请求、36 万 vCPU-秒

### 📝 前置要求

1. 安装 [gcloud CLI](https://cloud.google.com/sdk/docs/install)
2. 已创建 GCP 项目并启用计费
3. 本地已安装 Docker

---

## 快速部署

### 自动部署（推荐）

项目已提供一键部署脚本：

```bash
# 1. 设置 GCP 项目 ID
export GCP_PROJECT_ID="your-project-id"

# 2. 运行部署脚本
./deploy-gcp-cloudrun.sh
```

脚本会自动完成以下操作：
- ✅ 启用必要的 GCP API
- ✅ 创建 Artifact Registry 仓库
- ✅ 构建并推送 Docker 镜像
- ✅ 部署到 Cloud Run
- ✅ 创建 Cloud Scheduler 定时任务

### 手动部署

```bash
# 1. 登录 GCP
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# 2. 启用必要的 API
gcloud services enable \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    cloudscheduler.googleapis.com \
    secretmanager.googleapis.com

# 3. 创建 Artifact Registry 仓库
gcloud artifacts repositories create stanseradar \
    --repository-format=docker \
    --location=asia-east1 \
    --description="StanseRadar Docker repository"

# 4. 配置 Docker 认证
gcloud auth configure-docker asia-east1-docker.pkg.dev

# 5. 构建并推送镜像
gcloud builds submit --config=cloudbuild.yaml

# 6. 部署到 Cloud Run Job
# (详见脚本)
```

---

## 管理操作

### 日常操作

```bash
# 手动触发运行
gcloud run jobs execute stanseradar \
  --region=asia-east1 \
  --project=gen-lang-client-0960644135

# 查看最近 10 次执行记录
gcloud run jobs executions list \
  --job=stanseradar \
  --region=asia-east1 \
  --project=gen-lang-client-0960644135 \
  --limit=10

# 查看实时日志
gcloud logging read \
  "resource.type=cloud_run_job AND resource.labels.job_name=stanseradar" \
  --project=gen-lang-client-0960644135 \
  --limit=50
```

### 配置修改

```bash
# 修改环境变量
gcloud run jobs update stanseradar \
  --region=asia-east1 \
  --project=gen-lang-client-0960644135 \
  --update-env-vars="REPORT_MODE=daily"

# 改为每 30 分钟运行
gcloud scheduler jobs update http stanseradar-hourly \
  --location=asia-east1 \
  --schedule="*/30 * * * *" \
  --project=gen-lang-client-0960644135
```

### 暂停/恢复

```bash
# 暂停定时任务
gcloud scheduler jobs pause stanseradar-hourly \
  --location=asia-east1 \
  --project=gen-lang-client-0960644135

# 恢复定时任务
gcloud scheduler jobs resume stanseradar-hourly \
  --location=asia-east1 \
  --project=gen-lang-client-0960644135
```

---

## 成本估算

基于每天4次运行，每次约47秒：

| 服务 | 月用量 | 免费额度 | 超出费用 | 预估成本 |
|------|--------|---------|---------|---------|
| Cloud Run (CPU) | 16,920 秒 | 180,000 秒 | $0.00002400/秒 | **免费** (9.4%) |
| Cloud Run (内存) | 8,460 GB-秒 | 360,000 GB-秒 | $0.00000250/GB-秒 | **免费** (2.4%) |
| Cloud Run (请求) | ~120 次 | 2,000,000 次 | $0.40/百万次 | **免费** |
| Cloud Scheduler | 1 任务 | 3 任务 | $0.10/任务 | **免费** |
| Artifact Registry | ~500MB | 0.5GB | $0.10/GB/月 | **免费** |
| **总计** | - | - | - | **$0/月** ✅ |

> 🎉 **完全在免费额度内！**

---

## 相关文档

- [02-Deployment-Complete.md](02-Deployment-Complete.md) - 部署完成报告
- [03-Firestore-Integration.md](03-Firestore-Integration.md) - Firestore集成文档
- [04-Firestore-Schema.md](04-Firestore-Schema.md) - 数据结构设计
- [05-Cross-Project-Access.md](05-Cross-Project-Access.md) - 跨项目访问配置
