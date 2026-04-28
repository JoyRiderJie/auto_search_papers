# -*- coding: utf-8 -*-
import os
import time
import random
import requests
import argparse
import pandas as pd
from config import GITHUB_TOKEN

def search_papers_dblp(keyword, venues, limit=2000):
    """
    venues: 列表,如 ['CVPR', 'ICCV', 'TDSC', 'TMM']
    """
    base_url = "https://dblp.org/search/publ/api"
    results = []
    
    for venue in venues:
        # 构建查询语句,例如: "backdoor attack venue:CVPR:"
        query = f"\"{keyword}\" venue:{venue}"
        # query = f"{keyword} venue:{venue}:"
        print("query:", query)
        params = {
            'q': query,
            'format': 'json',
            'h': limit  # 每次搜索返回的数量
        }
        
        try:
            response = requests.get(base_url, params=params)
            if response.status_code == 200:
                data = response.json()
                hits = data.get('result', {}).get('hits', {}).get('hit', [])
                for hit in hits:
                    info = hit.get('info', {})
                    results.append({
                        'title': info.get('title'),
                        'venue': info.get('venue'),
                        'year': info.get('year'),
                        'url': info.get('ee') # 通常是 DOI 或 Arxiv 链接
                    })
            # 礼貌性延迟,避免被封 IP
            time.sleep(random.uniform(1, 2))
        except Exception as e:
            print(f"搜索 {venue} 时出错: {e}")
            
    return results

def find_real_code(paper_title, github_token):
    headers = {
        'Authorization': f'token {github_token}',
        'Accept': 'application/vnd.github.v3+json'
    }
    
    # 搜索仓库 (按匹配度排序)
    # 增加 "paper" 或 "code" 关键词提高准确率,但主要还是靠标题
    search_query = f'"{paper_title}" in:readme'
    search_url = f"https://api.github.com/search/repositories?q={search_query}&sort=best_match"
    
    try:
        resp = requests.get(search_url, headers=headers)
        if resp.status_code != 200: return None
        
        items = resp.json().get('items', [])[:5] # 检查前五个结果
        
        for item in items:
            owner = item['owner']['login']
            repo_name = item['name']
            
            # 判断是否为空仓库 (检查指定后缀文件)
            if check_files_exist(owner, repo_name, headers):
                return item['html_url']
                
    except Exception as e:
        print(f"GitHub 搜索出错: {e}")
    return None

def check_files_exist(owner, repo, headers):
    """
    检查仓库内是否存在实质性代码文件
    """
    # 获取根目录树
    tree_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/HEAD?recursive=1"
    r = requests.get(tree_url, headers=headers)
    
    if r.status_code == 200:
        tree = r.json().get('tree', [])
        target_exts = {'.py', '.ipynb', '.c', '.cpp', '.h', '.sh', '.java', '.go'}
        
        for file in tree:
            path = file.get('path', '').lower()
            if any(path.endswith(ext) for ext in target_exts):
                return True
    return False

def load_from_txt(file_path="venues.txt"):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            # 读取所有行,去除空格/空行
            venues = [line.strip() for line in f.readlines() if line.strip()]
        return venues
    except FileNotFoundError:
        print(f"错误:未找到 {file_path} 文件,请创建后重试！")
        return []

def parse_args():
    parser = argparse.ArgumentParser(description="论文开源代码检索工具(命令行版)")
    # 关键词参数:命令行传入(逗号分隔) / 读取keywords.txt
    parser.add_argument("-k", "--keywords", type=str, default=None,
                        help="搜索关键词,多个用逗号分隔,例:Backdoor Attack,Adversarial Attack")
    # 期刊参数:命令行传入(逗号分隔) / 读取venues.txt
    parser.add_argument("-v", "--venues", type=str, default=None,
                        help="目标期刊/会议,多个用逗号分隔,例:CVPR,TIFS,TDSC")
    # 起始年份
    parser.add_argument("-s", "--start", type=int, default=2025,
                        help="起始年份,默认2025")
    # 结束年份
    parser.add_argument("-e", "--end", type=int, default=2026,
                        help="结束年份,默认2026")
    # 输出目录
    parser.add_argument("-o", "--output_dir", type=str, default="./results",
                        help="输出目录路径,默认./results")
    return parser.parse_args()

def main():
    args = parse_args()
    start_year, end_year = args.start, args.end
    if args.keywords:
        keyword = args.keywords
    else:
        keyword = load_from_txt("./txt/keywords.txt")
        keyword = " ".join(keyword)
    
    if args.venues:
        target_venues = [v.strip() for v in args.venues.split(",")]
    else:
        target_venues = load_from_txt("./txt/venues.txt")
    
    if not keyword:
        print("❌ 未指定任何关键! 请检查keywords.txt或命令行参数")
        return
    if not target_venues:
        print("❌ 未指定任何期刊/会议! 请检查venues.txt")
        return

    print(f"开始在 {target_venues} 中搜索关键词: {keyword} 从 {start_year} 到 {end_year} 年份...")
    
    # 获取原始论文列表
    all_papers = search_papers_dblp(keyword, target_venues)
    
    papers = [
        p for p in all_papers 
        if p.get('year') and start_year <= int(p['year']) <= end_year
    ]
    print(f"初步搜索到 {len(all_papers)} 篇论文,经过 {start_year}-{end_year} 年份筛选后剩余 {len(papers)} 篇。")
    print("正在去 GitHub 检索开源代码...")

    final_report = []

    for paper in papers:
        title = paper['title'].rstrip('.') 
        year = paper['year']
        venue = paper['venue']
        print(f"[{year}] 正在匹配: {title} ({venue})")
        
        repo_url = find_real_code(title, GITHUB_TOKEN)
        
        if repo_url:
            paper['github_url'] = repo_url
            print(f" [OK] 找到代码: {repo_url}")
        else:
            paper['github_url'] = ""
            print(" [X] 未找到代码或为空仓库")
        final_report.append(paper)
        
        # 严格遵守 GitHub API 频率限制,每分钟最多 30 次搜索
        time.sleep(random.uniform(2, 2.5))

    if final_report:
        df = pd.DataFrame(final_report)
        df['paper'] = df['url'].apply(lambda x: f"[paper]({x})" if x else "")
        df['code'] = df['github_url'].apply(lambda x: f"[code]({x})" if x else "")
        df = df[['year', 'venue', 'title', 'paper', 'code']]
        df['year'] = df['year'].astype(int)
        df = df.sort_values(by='year', ascending=False, ignore_index=True)
        
        os.makedirs(args.output_dir, exist_ok=True)
        md_name = f"{args.output_dir}/{keyword.replace(' ', '-')}_{start_year}_{end_year}.md"
        
        with open(md_name, 'w', encoding='utf-8') as f:
            f.write(f"# 论文开源代码检索结果")
            f.write(f"🔍 搜索关键词:`{keyword}`&emsp;&emsp;")
            f.write(f"📅 年份范围:{start_year} - {end_year}&emsp;&emsp;")
            f.write(f"📊 总论文数量:{len(final_report)} 篇")
            f.write(df.to_markdown(index=False))
        print(f"任务完成,共处理 {len(final_report)} 篇论文,结果已保存为:{md_name}")
    else:
        print("在指定的年份范围内未找到匹配的论文。")

if __name__ == "__main__":
    main()