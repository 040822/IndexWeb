import yaml
import requests
from urllib.parse import urlparse
import os
from pathlib import Path

def extract_domain(url):
    """从URL中提取域名"""
    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path
    # 移除 www. 前缀以获取更简洁的文件名
    return domain

def download_favicon(url, save_dir):
    """下载网站的favicon，已存在则跳过"""
    domain = extract_domain(url)
    favicon_url = f"https://favicon.im/{domain}"

    # 创建保存目录
    os.makedirs(save_dir, exist_ok=True)

    # 生成文件名
    filename = f"{domain.replace(':', '-')}-favicon.ico"
    filepath = os.path.join(save_dir, filename)

    # 如果文件已存在且非空，则跳过下载
    if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
        print(f"· 已存在，跳过: {domain}")
        return f"/images/logos/{filename}"

    try:
        response = requests.get(favicon_url, timeout=10)
        if response.status_code == 200 and response.content:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"✓ 已下载: {domain}")
            return f"/images/logos/{filename}"
        else:
            print(f"✗ 下载失败: {domain} (HTTP {response.status_code})")
            return None
    except Exception as e:
        print(f"✗ 下载出错: {domain} - {str(e)}")
        return None

def process_sites(data, save_dir):
    """递归处理配置中的所有网站"""
    if isinstance(data, dict):
        for key, value in data.items():
            if key == 'url' and isinstance(value, str):
                # 找到URL，检查是否有对应的img字段
                return value
            elif isinstance(value, (dict, list)):
                process_sites(value, save_dir)
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and 'url' in item:
                url = item['url']
                new_img_path = download_favicon(url, save_dir)
                if new_img_path:
                    item['img'] = new_img_path

def main():
    config_file = '_config.webstack.yml'
    save_dir = './source/images/logos'
    
    # 读取配置文件
    with open(config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    print("开始下载网站图标...\n")
    
    # 处理所有包含网站列表的配置项
    site_categories = [
        'hotSites', 'researchSites', 'forumSites', 'ACGN', 
        'picSites', 'videoSites', 'shoppingSites', 'AITools', 
        'devTools', 'myBlog'
    ]
    
    for category in site_categories:
        if category in config:
            print(f"\n处理 {category}:")
            process_sites(config[category], save_dir)
    
    # 保存更新后的配置文件
    with open(config_file, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
    
    print("\n\n✓ 配置文件已更新！")

if __name__ == "__main__":
    main()
