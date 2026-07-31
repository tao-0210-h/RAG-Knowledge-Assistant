# ==============================================
# NovaTech GitHub Pages 部署脚本
# ==============================================
# 使用前请修改以下变量:
#   $githubUser  = 你的 GitHub 用户名
#   $repoName   = 你的仓库名

$githubUser = "你的GitHub用户名"
$repoName   = "novatech-knowledge-assistant"

$repoUrl = "https://github.com/$githubUser/$repoName.git"
$projectDir = "C:\Users\目标\Desktop\NovaTech企业新员工智能知识助"
$distDir    = "$projectDir\frontend\dist"

Write-Output "=========================================="
Write-Output "  NovaTech GitHub Pages 部署"
Write-Output "  目标: $repoUrl"
Write-Output "=========================================="
Write-Output ""

# Step 1: 推送源代码
Write-Output "[1/2] 推送源代码到 main 分支..."
Set-Location $projectDir
git remote remove origin 2>$null
git remote add origin $repoUrl
git branch -M main
git push -u origin main
if ($LASTEXITCODE -ne 0) { Write-Output "❌ 推送失败"; exit 1 }
Write-Output "✅ 源代码推送成功"

# Step 2: 推送 dist 到 gh-pages
Write-Output ""
Write-Output "[2/2] 推送前端到 gh-pages 分支..."
Set-Location $distDir
git init --initial-branch=gh-pages
git add .
git commit -m "deploy"
git remote add origin $repoUrl
git push -u origin gh-pages --force
Set-Location $projectDir
if ($LASTEXITCODE -ne 0) { Write-Output "❌ gh-pages 推送失败"; exit 1 }
Write-Output "✅ gh-pages 推送成功"

# Done
Write-Output ""
Write-Output "=========================================="
Write-Output "  部署完成！"
Write-Output "=========================================="
Write-Output ""
Write-Output "下一步 - 在 GitHub 网页上:"
Write-Output "  1. 打开仓库 Settings -> Pages"
Write-Output "  2. Source: Deploy from a branch"
Write-Output "  3. Branch: gh-pages / / (root)"
Write-Output "  4. 保存, 等待 1 分钟"
Write-Output ""
Write-Output "访问地址:"
Write-Output "  https://$githubUser.github.io/$repoName/"
Write-Output ""
Write-Output "演示账号: demo/demo123, admin/admin123"
