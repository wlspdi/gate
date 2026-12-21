import json, re, time
from datetime import datetime, timezone
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE = "https://www.gbmg.go.kr"
BOARDS = [
    {"name":"자유게시판","url":BASE+"/portal/bbs/list.do?mId=0304010000&ptIdx=23"},
    {"name":"시민홍보게시판","url":BASE+"/portal/bbs/list.do?mId=0304020000&ptIdx=24"},
    {"name":"유관기관소식","url":BASE+"/portal/bbs/list.do?mId=0301050000&ptIdx=70"},
]
HEADERS={"User-Agent":"Mozilla/5.0 (compatible; MungyeongBoardMonitor/1.0)"}
SESSION=requests.Session()
SESSION.headers.update(HEADERS)
# GitHub Actions Ubuntu의 시스템 CA 저장소를 사용합니다.
# 인증서 검증을 끄지 않고 TLS 연결을 검증합니다.
SYSTEM_CA="/etc/ssl/certs/ca-certificates.crt"
SESSION.verify = SYSTEM_CA
MAX_PAGES=2
MAX_POSTS_PER_BOARD=20

RULES = [
 ("도박·카지노", r"카지노|바카라|파워볼|토토사이트|스포츠토토|슬롯머신|바카라사이트|카지노사이트", 55),
 ("불법 대출 의심", r"무직자.?대출|당일.?대출|작업.?대출|개인돈|대출.?문의|대출.?가능|저금리.?대출", 35),
 ("성인·음란", r"성인.?방송|조건.?만남|출장안마|유흥.?알바|성인.?사이트|야동", 55),
 ("투자·수익 보장", r"원금.?보장|고수익.?보장|수익률.?보장|매일.?수익|수익.?확정|리딩방|급등주", 30),
 ("과장·상업 광고", r"무료.?상담|선착순.?마감|100% 환불|최저가|특별.?혜택|자격증.?취득|수강생.?모집|온라인.?교육", 18),
 ("피싱·외부 유도", r"카카오톡.?문의|텔레그램|오픈채팅|bit\.ly|tinyurl|단축.?url|http[s]?://", 12),
 ("반복 문자·링크", r"(.)\1{5,}|https?://[^\s]+", 8),
]
def clean(s):
    return re.sub(r"\s+"," ",s or "").strip()

def score_post(title, content, board):
    text=(title+" "+content).lower()
    score=0; reasons=[]
    for label,pattern,weight in RULES:
        if re.search(pattern,text,re.I):
            score += weight; reasons.append(label)
    if board=="시민홍보게시판" and any(x in text for x in ["모집","판매","상담","홍보","구매","신청"]):
        score += 10; reasons.append("홍보게시판 상업성 검토")
    return min(score,100), list(dict.fromkeys(reasons))

def get_soup(url):
    r=SESSION.get(url,timeout=25)
    r.raise_for_status()
    r.encoding=r.apparent_encoding or "utf-8"
    return BeautifulSoup(r.text,"html.parser")

def collect_board(board):
    found={}
    for page in range(1,MAX_PAGES+1):
        url=board["url"] + ("&pageIndex="+str(page) if page>1 else "")
        try:
            soup=get_soup(url)
        except Exception as e:
            print("목록 수집 실패:",board["name"],page,repr(e))
            continue
        links=soup.select('a[href*="view.do"]')
        print(board["name"],page,"페이지 상세 링크 후보",len(links),"개")
        for a in links:
            href=a.get("href","")
            if not href or "bIdx=" not in href: continue
            detail=urljoin(BASE,href)
            title=clean(a.get_text(" ",strip=True))
            if not title or detail in found: continue
            found[detail]=title
            if len(found)>=MAX_POSTS_PER_BOARD: break
        if len(found)>=MAX_POSTS_PER_BOARD: break
        time.sleep(0.7)
    posts=[]
    for detail,title in list(found.items()):
        try:
            soup=get_soup(detail)
            heading=soup.select_one("h3") or soup.select_one("h4") or soup.find(["h1","h2"])
            if heading:
                candidate=clean(heading.get_text(" ",strip=True))
                if candidate and len(candidate)>2: title=candidate
            main=soup.select_one(".board_view") or soup.select_one(".view_cont") or soup.select_one(".bbs_view") or soup.select_one("#contents") or soup.body
            content=clean(main.get_text(" ",strip=True)) if main else ""
            content=content[:5000]
            date_match=re.search(r"(20\d{2}[-.]\d{1,2}[-.]\d{1,2})",content)
            date=date_match.group(1).replace(".","-") if date_match else ""
            score,reasons=score_post(title,content,board["name"])
            posts.append({"board":board["name"],"title":title,"content":content[:700],"date":date,"url":detail,"score":score,"reasons":reasons,"source":"문경시청"})
            time.sleep(0.5)
        except Exception as e:
            print("상세 수집 실패:",detail,repr(e))
    return posts

def main():
    all_posts=[]
    for board in BOARDS:
        posts=collect_board(board)
        all_posts.extend(posts)
        print(board["name"],len(posts),"건")
    unique={p["url"]:p for p in all_posts}
    payload={"updated_at":datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),"posts":list(unique.values()),"sources":[{"name":b["name"],"url":b["url"]} for b in BOARDS]}
    with open("data.json","w",encoding="utf-8") as f:
        json.dump(payload,f,ensure_ascii=False,indent=2)
    print("저장 완료:",len(unique),"건")

if __name__=="__main__":
    main()
