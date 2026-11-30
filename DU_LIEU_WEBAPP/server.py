#!/usr/bin/env python3
"""Server lưu kết quả lớp học (Python stdlib + SQLite). Không dùng dịch vụ ngoài.
Chạy: HYDRO_ADMIN_TOKEN='<mã-mạnh>' python server.py
"""
import csv
import hashlib
import hmac
import io
import json
import os
import re
import sqlite3
import threading
import time
import unicodedata
from collections import defaultdict, deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HERE=Path(__file__).resolve().parent
DB_PATH=Path(os.environ.get('HYDRO_DB_PATH',str(HERE/'results.sqlite3'))).resolve()
HOST=os.environ.get('HYDRO_HOST','127.0.0.1')
PORT=int(os.environ.get('HYDRO_PORT','8000'))
ADMIN_TOKEN=os.environ.get('HYDRO_ADMIN_TOKEN','')
if len(ADMIN_TOKEN)<16:
 raise SystemExit('Cần thiết lập HYDRO_ADMIN_TOKEN tối thiểu 16 ký tự. Ví dụ: python -c "import secrets;print(secrets.token_urlsafe(24))"')
DB_PATH.parent.mkdir(parents=True,exist_ok=True)
limit_lock=threading.Lock();requests_by_ip=defaultdict(deque)


def connect():
 db=sqlite3.connect(DB_PATH,timeout=10)
 db.row_factory=sqlite3.Row
 db.execute('PRAGMA journal_mode=WAL')
 db.execute('PRAGMA busy_timeout=5000')
 return db


def initialize():
 with connect() as db:
  db.executescript('''
  CREATE TABLE IF NOT EXISTS visits (
   id INTEGER PRIMARY KEY AUTOINCREMENT, visitor_id TEXT NOT NULL,
   visited_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')));
  CREATE INDEX IF NOT EXISTS ix_visits_visitor ON visits(visitor_id);
  CREATE TABLE IF NOT EXISTS attempts (
   attempt_id TEXT PRIMARY KEY, visitor_id TEXT NOT NULL,
   student_name TEXT NOT NULL, class_name TEXT NOT NULL, student_key TEXT NOT NULL,
   game_id TEXT NOT NULL, game_name TEXT NOT NULL,
   score INTEGER NOT NULL, max_score INTEGER NOT NULL,
   correct INTEGER NOT NULL, total INTEGER NOT NULL, answered INTEGER NOT NULL,
   duration_spent INTEGER NOT NULL, finish_reason TEXT NOT NULL,
   finished_at TEXT NOT NULL, received_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
   review_json TEXT NOT NULL DEFAULT '[]');
  CREATE INDEX IF NOT EXISTS ix_attempts_student ON attempts(student_key);
  CREATE INDEX IF NOT EXISTS ix_attempts_game ON attempts(game_id);
  ''')


def text_value(d,key,maxlen=70,required=True):
 v=d.get(key,'')
 if not isinstance(v,str):raise ValueError(key+' phải là chuỗi')
 v=unicodedata.normalize('NFC',v.strip())
 if (required and not v) or len(v)>maxlen or any(ord(ch)<32 for ch in v):raise ValueError(key+' không hợp lệ')
 return v


def int_value(d,key,minv,maxv):
 v=d.get(key)
 if type(v) is not int or not minv<=v<=maxv:raise ValueError(key+' không hợp lệ')
 return v


def safe_csv_cell(v):
 s=str(v if v is not None else '')
 # Đề phòng công thức độc hại khi CSV được mở trong Excel.
 if s.lstrip().startswith(('=','+','-','@','\t','\r')):return "'"+s
 return s


def throttle(ip,limit):
 now=time.monotonic()
 with limit_lock:
  q=requests_by_ip[ip]
  while q and q[0]<now-60:q.popleft()
  if len(q)>=limit:return False
  q.append(now)
  if len(requests_by_ip)>8000:
   for k in list(requests_by_ip)[:2000]:
    if not requests_by_ip[k] or requests_by_ip[k][-1]<now-60:requests_by_ip.pop(k,None)
 return True


class Handler(BaseHTTPRequestHandler):
 server_version='HydroClassroom/1.0'
 def log_message(self,format,*args):
  # Không ghi tên/lớp hoặc body yêu cầu vào access log.
  print('%s %s' % (datetime.now(timezone.utc).isoformat(),format%args))
 def headers_base(self,status,content_type='application/json; charset=utf-8',size=None):
  self.send_response(status)
  self.send_header('Content-Type',content_type)
  self.send_header('Cache-Control','no-store')
  self.send_header('X-Content-Type-Options','nosniff')
  self.send_header('Referrer-Policy','no-referrer')
  self.send_header('X-Frame-Options','DENY')
  if size is not None:self.send_header('Content-Length',str(size))
  self.end_headers()
 def respond(self,status,obj):
  buf=json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode('utf-8')
  self.headers_base(status,size=len(buf));self.wfile.write(buf)
 def read_payload(self):
  try:size=int(self.headers.get('Content-Length','0'))
  except ValueError:raise ValueError('Dữ liệu không hợp lệ')
  if size<2 or size>150000:raise ValueError('Dữ liệu vượt giới hạn')
  if 'application/json' not in self.headers.get('Content-Type',''):raise ValueError('Chỉ nhận JSON')
  body=json.loads(self.rfile.read(size).decode('utf-8'))
  if not isinstance(body,dict):raise ValueError('Sai định dạng JSON')
  return body
 def admin(self):
  token=self.headers.get('Authorization','')
  expected='Bearer '+ADMIN_TOKEN
  if not hmac.compare_digest(token.encode(),expected.encode()):
   self.respond(401,{'error':'Cần mã quản trị hợp lệ'});return False
  return True
 def safe_origin(self):
  origin=self.headers.get('Origin','')
  if origin and urlsplit(origin).netloc!=self.headers.get('Host',''):
   self.respond(403,{'error':'Chỉ nhận yêu cầu cùng website'});return False
  return True
 def do_GET(self):
  path=urlsplit(self.path).path
  if path in ('/','/index.html'):
   raw=(HERE.parent/'index.html').read_bytes()
   self.headers_base(200,'text/html; charset=utf-8',len(raw));self.wfile.write(raw);return
  if path=='/api/health':return self.respond(200,{'service':'hydrocarbon-classroom','online':True,'storage':'sqlite'})
  if path in ('/api/stats','/api/attempts','/api/export.csv'):
   if not self.admin():return
   if not throttle('admin:'+self.client_address[0],180):return self.respond(429,{'error':'Quá nhiều yêu cầu'})
   with connect() as db:
    if path=='/api/stats':
     visits_total=db.execute('SELECT COUNT(*) FROM visits').fetchone()[0]
     unique_browsers=db.execute('SELECT COUNT(DISTINCT visitor_id) FROM visits').fetchone()[0]
     attempts_total=db.execute('SELECT COUNT(*) FROM attempts').fetchone()[0]
     unique_students=db.execute('SELECT COUNT(DISTINCT student_key) FROM attempts').fetchone()[0]
     games=[{'gameId':r[0],'gameName':r[1],'count':r[2],'averagePercent':round(r[3],1)}
      for r in db.execute('''SELECT game_id,MAX(game_name),COUNT(*),AVG(100.0*score/max_score)
        FROM attempts GROUP BY game_id ORDER BY game_id''')]
     return self.respond(200,{'visitsTotal':visits_total,'uniqueBrowsers':unique_browsers,'attemptsTotal':attempts_total,'uniqueStudents':unique_students,'byGame':games})
    if path=='/api/attempts':
     rows=db.execute('''SELECT attempt_id,finished_at,student_name,class_name,game_id,game_name,
      score,max_score,correct,total,answered,finish_reason FROM attempts ORDER BY received_at DESC LIMIT 200''').fetchall()
     return self.respond(200,{'attempts':[dict(attemptId=r[0],finishedAt=r[1],name=r[2],className=r[3],gameId=r[4],gameName=r[5],score=r[6],max=r[7],correct=r[8],total=r[9],answered=r[10],finishReason=r[11]) for r in rows]})
    if path=='/api/export.csv':
     records=db.execute('''SELECT finished_at,student_name,class_name,game_id,game_name,score,max_score,correct,total,answered,finish_reason FROM attempts ORDER BY received_at DESC''').fetchall()
     f=io.StringIO();w=csv.writer(f)
     w.writerow(['Ngày giờ','Họ tên học sinh/đội','Lớp','Mã game','Tên game','Điểm','Điểm tối đa','Số câu đúng','Tổng câu','Số câu đã trả lời','Trạng thái'])
     for row in records:w.writerow([safe_csv_cell(x) for x in row])
     data=('\ufeff'+f.getvalue()).encode('utf-8')
     self.headers_base(200,'text/csv; charset=utf-8',len(data));self.wfile.write(data);return
  return self.respond(404,{'error':'Không tìm thấy trang'})
 def do_POST(self):
  path=urlsplit(self.path).path
  if path not in ('/api/visit','/api/attempt'):return self.respond(404,{'error':'Không tìm thấy API'})
  if not self.safe_origin():return
  if not throttle(self.client_address[0]+path,100 if path=='/api/visit' else 30):return self.respond(429,{'error':'Vui lòng thử lại sau'})
  try:
   obj=self.read_payload()
   visitor_id=text_value(obj,'visitorId',80)
   if not re.fullmatch('[A-Za-z0-9-]{12,80}',visitor_id):raise ValueError('Mã trình duyệt không hợp lệ')
   if path=='/api/visit':
    with connect() as db:db.execute('INSERT INTO visits(visitor_id) VALUES(?)',(visitor_id,))
    return self.respond(201,{'ok':True})
   attempt_id=text_value(obj,'attemptId',80)
   if not re.fullmatch('[A-Za-z0-9-]{8,80}',attempt_id):raise ValueError('Mã lượt nộp không hợp lệ')
   name=text_value(obj,'name',65);cls=text_value(obj,'className',40)
   game_id=text_value(obj,'gameId',40);game_name=text_value(obj,'gameName',120)
   score=int_value(obj,'score',0,10000);maxscore=int_value(obj,'max',10,10000)
   correct=int_value(obj,'correct',0,500);total=int_value(obj,'total',1,500)
   answered=int_value(obj,'answered',0,500);duration=int_value(obj,'durationSpent',0,7200)
   finish_reason=text_value(obj,'finishReason',30)
   finished_at=text_value(obj,'finishedAt',60)
   if game_id.startswith('ex_'):
    if not(correct<=answered<=total==40 and maxscore==1000 and 0<=score<=1000):raise ValueError('Điểm đề thi không hợp lệ')
   elif not(correct<=answered<=total and score==correct*10 and maxscore==total*10):raise ValueError('Điểm hoặc số câu không nhất quán')
   if game_id not in ('g1','g2','g3','g4','g5','tf','practice') and not re.fullmatch(r'ex_[AU][123]',game_id):raise ValueError('Mã trò chơi không có trong hệ thống')
   if finish_reason not in ('timeout','completed'):raise ValueError('Trạng thái hoàn thành không hợp lệ')
   detail=obj.get('details',[])
   if not isinstance(detail,list) or len(detail)>500:raise ValueError('Danh sách câu trả lời không hợp lệ')
   clean=[]
   for x in detail:
    if not isinstance(x,dict):continue
    source=x.get('sourceId','');source=source[:80] if isinstance(source,str) else ''
    choice=x.get('selected',-1);ans=x.get('answer',-1)
    if type(choice) is not int or type(ans) is not int:continue
    level=x.get('level','');level=level[:50] if isinstance(level,str) else ''
    clean.append({'sourceId':source,'selected':choice,'answer':ans,'level':level,'correct':choice==ans})
   key=hashlib.sha256((name.casefold()+'|'+cls.casefold()).encode('utf-8')).hexdigest()
   with connect() as db:
    db.execute('''INSERT OR IGNORE INTO attempts(attempt_id,visitor_id,student_name,class_name,student_key,
    game_id,game_name,score,max_score,correct,total,answered,duration_spent,finish_reason,finished_at,review_json)
    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
    (attempt_id,visitor_id,name,cls,key,game_id,game_name,score,maxscore,correct,total,answered,duration,finish_reason,finished_at,json.dumps(clean,ensure_ascii=False)))
   return self.respond(201,{'ok':True,'attemptId':attempt_id})
  except (ValueError,UnicodeError,json.JSONDecodeError) as ex:return self.respond(400,{'error':str(ex)[:120]})
  except sqlite3.Error:return self.respond(503,{'error':'Không ghi được kết quả, vui lòng thử lại'})


if __name__=='__main__':
 initialize()
 print('WebApp: http://%s:%d' %(HOST,PORT))
 print('Database:',DB_PATH)
 print('Chế độ mạng LAN: HYDRO_HOST=0.0.0.0 (chỉ trong mạng tin cậy).')
 ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
