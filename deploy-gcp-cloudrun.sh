#!/bin/bash

# ============================================================
# TrendRadar - Google Cloud Run 部署脚本
# ============================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
BOLD='\033[1m'
NC='\033[0m'

echo -e "${BOLD}╔════════════════════════════════════════╗${NC}"
echo -e "${BOLD}║  TrendRadar GCP Cloud Run 部署工具    ║${NC}"
echo -e "${BOLD}╚════════════════════════════════════════╝${NC}"
echo ""

# ============================================================
# 配置变量（请根据实际情况修改）
# ============================================================

# GCP 项目配置
PROJECT_ID="${GCP_PROJECT_ID:-your-project-id}"
REGION="${GCP_REGION:-asia-east1}"
REPOSITORY_NAME="trendradar"
SERVICE_NAME="trendradar"

# Docker 镜像配置
IMAGE_NAME="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY_NAME}/app"
IMAGE_TAG="latest"

# Cloud Run 配置
MEMORY="512Mi"
CPU="1"
TIMEOUT="900"
MIN_INSTANCES="0"
MAX_INSTANCES="1"

# Cloud Scheduler 配置
SCHEDULER_JOB_NAME="trendradar-hourly"
SCHEDULER_SCHEDULE="0 * * * *"  # 每小时运行一次
SCHEDULER_TIMEZONE="Asia/Shanghai"

# ============================================================
# 函数定义
# ============================================================

print_step() {
    echo -e "\n${BLUE}[Step] $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

check_command() {
    if ! command -v $1 &> /dev/null; then
        print_error "$1 未安装，请先安装"
        exit 1
    fi
}

# ============================================================
# 前置检查
# ============================================================

print_step "检查依赖工具..."
check_command gcloud
check_command docker
print_success "依赖工具检查完成"

# 检查是否已登录
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" &> /dev/null; then
    print_warning "未登录 GCP，请先运行: gcloud auth login"
    exit 1
fi

# 检查项目 ID
if [ "$PROJECT_ID" = "your-project-id" ]; then
    print_error "请先设置 GCP_PROJECT_ID 环境变量或修改脚本中的 PROJECT_ID"
    echo "示例: export GCP_PROJECT_ID=my-project-123"
    exit 1
fi

print_success "当前项目: $PROJECT_ID"
print_success "当前区域: $REGION"

# 设置项目
gcloud config set project $PROJECT_ID

# ============================================================
# 启用必要的 API
# ============================================================

print_step "启用必要的 GCP API..."
gcloud services enable \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    cloudscheduler.googleapis.com \
    secretmanager.googleapis.com \
    cloudbuild.googleapis.com
print_success "API 启用完成"

# ============================================================
# 创建 Artifact Registry 仓库
# ============================================================

print_step "创建 Artifact Registry 仓库..."
if gcloud artifacts repositories describe $REPOSITORY_NAME \
    --location=$REGION &> /dev/null; then
    print_warning "仓库 $REPOSITORY_NAME 已存在，跳过创建"
else
    gcloud artifacts repositories create $REPOSITORY_NAME \
        --repository-format=docker \
        --location=$REGION \
        --description="TrendRadar Docker repository"
    print_success "仓库创建完成"
fi

# 配置 Docker 认证
gcloud auth configure-docker ${REGION}-docker.pkg.dev
print_success "Docker 认证配置完成"

# ============================================================
# 构建并推送 Docker 镜像
# ============================================================

print_step "构建 Docker 镜像..."
docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -f docker/Dockerfile .
print_success "镜像构建完成"

print_step "推送镜像到 Artifact Registry..."
docker push ${IMAGE_NAME}:${IMAGE_TAG}
print_success "镜像推送完成"

# ============================================================
# 创建 Secret（可选）
# ============================================================

print_step "配置 Secret Manager（可选）..."
echo -e "${YELLOW}"
read -p "是否使用 Secret Manager 存储敏感信息？(y/N): " use_secrets
echo -e "${NC}"

if [[ "$use_secrets" =~ ^[Yy]$ ]]; then
    print_warning "请手动创建以下 Secret（如果还没有）："
    echo "  gcloud secrets create feishu-webhook --data-file=-"
    echo "  gcloud secrets create telegram-bot-token --data-file=-"
    echo "  gcloud secrets create ai-api-key --data-file=-"
    echo ""
    read -p "按 Enter 继续..."
fi

# ============================================================
# 部署到 Cloud Run
# ============================================================

print_step "部署到 Cloud Run..."

# 基础部署命令
DEPLOY_CMD="gcloud run deploy $SERVICE_NAME \
    --image=${IMAGE_NAME}:${IMAGE_TAG} \
    --platform=managed \
    --region=$REGION \
    --memory=$MEMORY \
    --cpu=$CPU \
    --timeout=$TIMEOUT \
    --min-instances=$MIN_INSTANCES \
    --max-instances=$MAX_INSTANCES \
    --no-allow-unauthenticated \
    --set-env-vars=RUN_MODE=once,ENABLE_CRAWLER=true,ENABLE_NOTIFICATION=true,TZ=Asia/Shanghai"

# 如果使用 Secret Manager
if [[ "$use_secrets" =~ ^[Yy]$ ]]; then
    DEPLOY_CMD="$DEPLOY_CMD \
        --set-secrets=FEISHU_WEBHOOK_URL=feishu-webhook:latest,AI_API_KEY=ai-api-key:latest"
fi

# 执行部署
eval $DEPLOY_CMD
print_success "Cloud Run 部署完成"

# 获取服务 URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
    --region=$REGION \
    --format='value(status.url)')
print_success "服务 URL: $SERVICE_URL"

# ============================================================
# 创建 Cloud Scheduler 定时任务
# ============================================================

print_step "创建 Cloud Scheduler 定时任务..."

# 获取服务账号
SERVICE_ACCOUNT=$(gcloud run services describe $SERVICE_NAME \
    --region=$REGION \
    --format='value(spec.template.spec.serviceAccountName)')

if [ -z "$SERVICE_ACCOUNT" ]; then
    SERVICE_ACCOUNT="${PROJECT_ID}@appspot.gserviceaccount.com"
fi

# 检查 Scheduler Job 是否已存在
if gcloud scheduler jobs describe $SCHEDULER_JOB_NAME \
    --location=$REGION &> /dev/null; then
    print_warning "定时任务已存在，更新中..."
    gcloud scheduler jobs update http $SCHEDULER_JOB_NAME \
        --location=$REGION \
        --schedule="$SCHEDULER_SCHEDULE" \
        --uri="$SERVICE_URL" \
        --http-method=POST \
        --oidc-service-account-email=$SERVICE_ACCOUNT \
        --time-zone="$SCHEDULER_TIMEZONE"
else
    gcloud scheduler jobs create http $SCHEDULER_JOB_NAME \
        --location=$REGION \
        --schedule="$SCHEDULER_SCHEDULE" \
        --uri="$SERVICE_URL" \
        --http-method=POST \
        --oidc-service-account-email=$SERVICE_ACCOUNT \
        --time-zone="$SCHEDULER_TIMEZONE"
fi

print_success "定时任务创建/更新完成"

# ============================================================
# 完成
# ============================================================

echo ""
echo -e "${BOLD}╔════════════════════════════════════════╗${NC}"
echo -e "${BOLD}║           部署完成！                   ║${NC}"
echo -e "${BOLD}╚════════════════════════════════════════╝${NC}"
echo ""
echo "📋 部署信息:"
echo "  • 项目 ID: $PROJECT_ID"
echo "  • 区域: $REGION"
echo "  • 服务名称: $SERVICE_NAME"
echo "  • 服务 URL: $SERVICE_URL"
echo "  • 定时任务: $SCHEDULER_SCHEDULE ($SCHEDULER_TIMEZONE)"
echo ""
echo "📖 后续操作:"
echo "  1. 配置环境变量:"
echo "     gcloud run services update $SERVICE_NAME --region=$REGION --set-env-vars=KEY=VALUE"
echo ""
echo "  2. 手动触发运行:"
echo "     gcloud scheduler jobs run $SCHEDULER_JOB_NAME --location=$REGION"
echo ""
echo "  3. 查看日志:"
echo "     gcloud run services logs read $SERVICE_NAME --region=$REGION --limit=50"
echo ""
echo "  4. 查看 Scheduler 状态:"
echo "     gcloud scheduler jobs describe $SCHEDULER_JOB_NAME --location=$REGION"
echo ""
echo "  5. 更新服务:"
echo "     重新运行此脚本即可"
echo ""
