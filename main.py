import os
import re
from html.parser import HTMLParser

class InstagramHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.users = {}
        self.in_id_span = False
        self.in_name_span = False
        self.current_id = None
        self.current_name = ""
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        class_str = attrs_dict.get("class", "")
        
        # Check specific classes
        if tag == "span" and "_ap3a _aaco _aacw _aacx _aad7 _aade" == class_str:
            self.in_id_span = True
            
        if tag == "span" and "x1lliihq x193iq5w x6ikm8r x10wlt62 xlyipyv xuxw1ft" == class_str:
            self.in_name_span = True

    def handle_endtag(self, tag):
        if tag == "span":
            if self.in_id_span:
                self.in_id_span = False
            if self.in_name_span:
                self.in_name_span = False
                if self.current_id is not None:
                    # Cleanup name spacing
                    clean_name = re.sub(r'\s+', ' ', self.current_name).strip()
                    self.users[self.current_id] = clean_name
                    
                    # Reset variables
                    self.current_id = None
                    self.current_name = ""

    def handle_data(self, data):
        data = data.strip()
        if not data:
            return
            
        if self.in_id_span:
            if self.current_id is None:
                self.current_id = data
            else:
                self.current_id += data
        elif self.in_name_span:
            self.current_name += data + " " # add space in case of multiple data blocks

def extract_users(filename):
    parser = InstagramHTMLParser()
    if not os.path.exists(filename):
        return {}
    with open(filename, 'r', encoding='utf-8') as f:
        parser.feed(f.read())
    return parser.users

if __name__ == "__main__":
    base_dir = "."
    follower_path = os.path.join(base_dir, "follower.html")
    following_path = os.path.join(base_dir, "following.html")
    result_path = os.path.join(base_dir, "result.txt")
    
    # 1. follower.html에서 follower의 id를 추출한다.
    follower_dict = extract_users(follower_path)
    
    # 2. following.html에서 following의 id를 추출한다.
    following_dict = extract_users(following_path)
    
    # 여기서 following에는 있는데, follower에는 없는 id와 계정의 이름을 추출
    # 단, 이름에 "同志社", "京田辺", "今出川"가 포함된 계정은 제외한다.
    # 또한, ID에 "doshisha", "shinmachi", "imadegawa", "kyotanabe"가 포함된 계정도 제외한다.
    id_exclude_kws = ["doshisha", "shinmachi", "imadegawa", "kyotanabe"]
    diff = {
        k: v for k, v in following_dict.items() 
        if k not in follower_dict 
        and not any(kw in v for kw in ["同志社", "京田辺", "今出川"]) 
        and (k is not None and not any(kw in k.lower() for kw in id_exclude_kws))
    }
    
    # result.txt에 출력한다.
    with open(result_path, 'w', encoding='utf-8') as rf:
        rf.write(f"총 {len(diff)} 명의 계정이 나를 팔로우하지 않습니다.\n")
        rf.write("-" * 40 + "\n")
        for idx, (user_id, name) in enumerate(diff.items(), 1):
            ig_link = f"https://instagram.com/{user_id}"
            if name:
                rf.write(f"{idx}. {ig_link} (이름: {name})\n")
            else:
                rf.write(f"{idx}. {ig_link}\n")
    
    print(f"작업 완료: {len(diff)}명의 목록을 {result_path}에 저장했습니다.")
    
    # 3. 그후, follower.html과 following.html 을 초기화 시킨다.
    with open(follower_path, 'w', encoding='utf-8') as f:
        f.write("")
        
    with open(following_path, 'w', encoding='utf-8') as f:
        f.write("")
        
    print("follower.html과 following.html 파일이 초기화되었습니다.")
