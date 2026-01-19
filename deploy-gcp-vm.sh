#!/bin/bash

# ============================================================
# TrendRadar - Google Compute Engine VM 部署脚本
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
echo -e "${BOLD}║  TrendRadar GCP Compute Engine 部署    ║${NC}"
echo -e "${BOLD}╚════════════════════════════════════════╝${NC}"
echo ""

# ============================================================
# 配置变量
# ============================================================

PROJECT_ID="${GCP_PROJECT_ID:-your-project-id}"
ZONE="${GCP_ZONE:-asia-east1-b}"
INSTANCE_NAME="trendradar-vm"
MACHINE_TYPE="e2-micro"  # 免费额度
BOOT_DISK_SIZE="10GB"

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

# ============================================================
# 检查配置
# ============================================================

if [ "$PROJECT_ID" = "your-project-id" ]; then
    print_error "请先设置 GCP_PROJECT_ID 环境变量"
    echo "示例: export GCP_PROJECT_ID=my-project-123"
    exit 1
fi

gcloud config set project $PROJECT_ID

# ============================================================
# 创建 VM 实例
# ============================================================

print_step "创建 VM 实例..."

if gcloud compute instances describe $INSTANCE_NAME --zone=$ZONE &> /dev/null; then
    print_warning "VM 实例已存在"
    read -p "是否删除并重建？(y/N): " rebuild
    if [[ "$rebuild" =~ ^[Yy]$ ]]; then
        gcloud compute instances delete $INSTANCE_NAME --zone=$ZONE --quiet
    else
        print_warning "跳过 VM 创建"
        exit 0
    fi
fi

gcloud compute instances create $INSTANCE_NAME \
    --zone=$ZONE \
    --machine-type=$MACHINE_TYPE \
    --image-family=ubuntu-2204-lts \
    --image-project=ubuntu-os-cloud \
    --boot-disk-size=$BOOT_DISK_SIZE \
    --boot-disk-type=pd-standard \
    --tags=http-server \
    --metadata=startup-script='#!/bin/bash
# 安装 Docker
apt-get update
apt-get install -y docker.io docker-compose git
systemctl enable docker
systemctl start docker
usermod -aG docker $(whoami)
'

print_success "VM 实例创建完成"

# ============================================================
# 等待实例启动
# ============================================================

print_step "等待实例启动..."
sleep 30
print_success "实例已启动"

# ============================================================
# 生成部署命令
# ============================================================

echo ""
echo -e "${BOLD}╔════════════════════════════════════════╗${NC}"
echo -e "${BOLD}║           部署完成！                   ║${NC}"
echo -e "${BOLD}╚════════════════════════════════════════╝${NC}"
echo ""
echo "📋 后续操作:"
echo ""
echo "  1️⃣  SSH 连接到 VM:"
echo "     gcloud compute ssh $INSTANCE_NAME --zone=$ZONE"
echo ""
echo "  2️⃣  在 VM 中运行以下命令部署项目:"
echo ""
echo "     # 克隆项目"
echo "     git clone https://github.com/sansan0/TrendRadar.git"
echo "     cd TrendRadar"
echo ""
echo "     # 创建配置目录"
echo "     mkdir -p config docker output"
echo ""
echo "     # 下载配置文件"
echo "     wget https://raw.githubusercontent.com/sansan0/TrendRadar/master/config/config.yaml -P config/"
echo "     wget https://raw.githubusercontent.com/sansan0/TrendRadar/master/docker/.env -P docker/"
echo "     wget https://raw.githubusercontent.com/sansan0/TrendRadar/master/docker/docker-compose.yml -P docker/"
echo ""
echo "     # 编辑配置文件（添加 webhook、API key 等）"
echo "     nano docker/.env"
echo "     nano config/config.yaml"
echo ""
echo "     # 启动服务"
echo "     cd docker"
echo "     sudo docker-compose pull"
echo "     sudo docker-compose up -d"
echo ""
echo "     # 查看日志"
echo "     sudo docker logs -f trendradar"
echo ""
echo "  3️⃣  配置防火墙（如需 Web 访问）:"
echo "     gcloud compute firewall-rules create allow-trendradar-web \\"
echo "       --allow=tcp:8080 \\"
echo "       --target-tags=http-server"
echo ""
echo "  4️⃣  获取 VM 外部 IP:"
echo "     gcloud compute instances describe $INSTANCE_NAME \\"
echo "       --zone=$ZONE \\"
echo "       --format='get(networkInterfaces[0].accessConfigs[0].natIP)'"
echo ""
