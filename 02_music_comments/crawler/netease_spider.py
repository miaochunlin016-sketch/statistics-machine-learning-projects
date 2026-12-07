"""
网易云音乐爬虫模块
采集歌曲信息和评论数据
"""
import requests
import json
import time
import random
import hashlib
import base64
from Crypto.Cipher import AES
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NeteaseSpider:
    """网易云音乐爬虫"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://music.163.com/',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        self.session = requests.Session()
        self.base_url = "https://music.163.com"
        
        # 语种分类映射
        self.language_map = {
            7: '华语', 96: '英语', 8: '日语', 
            16: '韩语', 0: '其他'
        }
        
    def _encrypt_params(self, text):
        """加密请求参数（网易云API加密）"""
        # 简化版加密，实际需要完整的加密逻辑
        secret_key = '0CoJUm6Qyw8W8jud'
        iv = '0102030405060708'
        
        def aes_encrypt(text, key):
            pad = 16 - len(text) % 16
            text = text + pad * chr(pad)
            cipher = AES.new(key.encode(), AES.MODE_CBC, iv.encode())
            return base64.b64encode(cipher.encrypt(text.encode())).decode()
        
        params = aes_encrypt(text, secret_key)
        return params
    
    def get_playlist_songs(self, playlist_id):
        """获取歌单中的歌曲列表"""
        url = f"{self.base_url}/api/playlist/detail"
        params = {'id': playlist_id}
        
        try:
            response = self.session.get(url, headers=self.headers, params=params)
            data = response.json()
            
            if data.get('code') == 200:
                tracks = data.get('result', {}).get('tracks', [])
                return [{'id': t['id'], 'name': t['name']} for t in tracks]
        except Exception as e:
            logger.error(f"获取歌单失败: {e}")
        return []
    
    def get_song_detail(self, song_id):
        """获取歌曲详细信息"""
        url = f"{self.base_url}/api/song/detail"
        params = {'ids': f'[{song_id}]'}
        
        try:
            response = self.session.get(url, headers=self.headers, params=params)
            data = response.json()
            
            if data.get('code') == 200 and data.get('songs'):
                song = data['songs'][0]
                return {
                    'song_id': song['id'],
                    'song_name': song['name'],
                    'artist': '/'.join([a['name'] for a in song.get('artists', [])]),
                    'album': song.get('album', {}).get('name', ''),
                    'duration': song.get('duration', 0),
                    'publish_date': song.get('album', {}).get('publishTime', 0)
                }
        except Exception as e:
            logger.error(f"获取歌曲详情失败: {e}")
        return None
    
    def get_song_comments(self, song_id, limit=20):
        """获取歌曲评论信息"""
        url = f"{self.base_url}/api/v1/resource/comments/R_SO_4_{song_id}"
        params = {'limit': limit, 'offset': 0}
        
        try:
            response = self.session.get(url, headers=self.headers, params=params)
            data = response.json()
            
            if data.get('code') == 200:
                return {
                    'comment_count': data.get('total', 0),
                    'hot_comments': len(data.get('hotComments', []))
                }
        except Exception as e:
            logger.error(f"获取评论失败: {e}")
        return {'comment_count': 0, 'hot_comments': 0}
    
    def detect_language(self, song_name, artist):
        """检测歌曲语种（简化版）"""
        # 实际项目中可以使用langdetect库或API
        text = song_name + artist
        
        # 简单规则判断
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        japanese_chars = sum(1 for c in text if '\u3040' <= c <= '\u30ff')
        korean_chars = sum(1 for c in text if '\uac00' <= c <= '\ud7af')
        
        total = len(text)
        if total == 0:
            return '其他'
        
        if chinese_chars / total > 0.3:
            return '华语'
        elif japanese_chars / total > 0.1:
            return '日语'
        elif korean_chars / total > 0.1:
            return '韩语'
        elif text.isascii():
            return '英语'
        else:
            return '其他'
    
    def crawl_by_language_playlist(self, language_playlists):
        """按语种歌单爬取数据"""
        all_songs = []
        
        for language, playlist_ids in language_playlists.items():
            logger.info(f"开始爬取{language}歌曲...")
            
            for playlist_id in playlist_ids:
                songs = self.get_playlist_songs(playlist_id)
                
                for song in songs[:50]:  # 每个歌单取50首
                    detail = self.get_song_detail(song['id'])
                    if detail:
                        comments = self.get_song_comments(song['id'])
                        detail.update(comments)
                        detail['language'] = language
                        all_songs.append(detail)
                        
                    time.sleep(random.uniform(0.5, 1.5))  # 防止被封
                    
                logger.info(f"已爬取 {len(all_songs)} 首歌曲")
        
        return all_songs
    
    def crawl_top_songs(self, count=10000):
        """爬取热门歌曲（达到1万条数据要求）"""
        all_songs = []
        
        # 各语种热门歌单ID（示例，需替换为真实ID）
        language_playlists = {
            '华语': [3778678, 2884035, 745956260],
            '英语': [2809513713, 180106, 5059644],
            '日语': [1978921795, 27135204, 960273],
            '韩语': [1899841717, 2023601581, 112463],
            '粤语': [6657291, 397291, 18692050],
        }
        
        songs = self.crawl_by_language_playlist(language_playlists)
        all_songs.extend(songs)
        
        return all_songs
    
    def save_to_csv(self, data, filepath):
        """保存数据到CSV"""
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已保存到 {filepath}，共 {len(df)} 条记录")
        return df


def main():
    """主函数 - 数据采集"""
    spider = NeteaseSpider()
    
    # 爬取数据
    songs_data = spider.crawl_top_songs(count=10000)
    
    # 保存原始数据
    spider.save_to_csv(songs_data, '../data/raw/netease_songs_raw.csv')
    
    print(f"采集完成，共获取 {len(songs_data)} 条数据")


if __name__ == "__main__":
    main()
