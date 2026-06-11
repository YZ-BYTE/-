import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.models import Movie

Base.metadata.create_all(bind=engine)

db = SessionLocal()
try:
    if db.query(Movie).count() == 0:
        test_movies = [
            {
                "douban_id": "1292052",
                "title": "肖申克的救赎",
                "poster_url": "https://image.tmdb.org/t/p/w500/q6y0Go1tsGEsmtFryDOJo3dEmqu.jpg",
                "director": "弗兰克·德拉邦特",
                "actors": "蒂姆·罗宾斯, 摩根·弗里曼, 鲍勃·冈顿",
                "year": 1994,
                "douban_rating": 9.7,
                "source": "tmdb"
            },
            {
                "douban_id": "1291561",
                "title": "霸王别姬",
                "poster_url": "https://image.tmdb.org/t/p/w500/htSHbFsj1ism-9ADXRA0NmlrnXc.jpg",
                "director": "陈凯歌",
                "actors": "张国荣, 巩俐, 张丰毅",
                "year": 1993,
                "douban_rating": 9.6,
                "source": "tmdb"
            },
            {
                "douban_id": "1295644",
                "title": "阿甘正传",
                "poster_url": "https://image.tmdb.org/t/p/w500/arw2vcBveWOVZr6pxd9XTd1TdQa.jpg",
                "director": "罗伯特·泽米吉斯",
                "actors": "汤姆·汉克斯, 罗宾·怀特, 加里·西尼斯",
                "year": 1994,
                "douban_rating": 9.5,
                "source": "tmdb"
            },
            {
                "douban_id": "1292720",
                "title": "泰坦尼克号",
                "poster_url": "https://image.tmdb.org/t/p/w500/6FfCtAuVAW8XJjZ7eWeLibRLWTw.jpg",
                "director": "詹姆斯·卡梅隆",
                "actors": "莱昂纳多·迪卡普里奥, 凯特·温丝莱特, 比利·赞恩",
                "year": 1997,
                "douban_rating": 9.4,
                "source": "tmdb"
            },
            {
                "douban_id": "1292063",
                "title": "这个杀手不太冷",
                "poster_url": "https://image.tmdb.org/t/p/w500/wXqmEfW2kgXIM76nMTsqrNGUHEG.jpg",
                "director": "吕克·贝松",
                "actors": "让·雷诺, 娜塔莉·波特曼, 加里·奥德曼",
                "year": 1994,
                "douban_rating": 9.4,
                "source": "tmdb"
            },
            {
                "douban_id": "1291584",
                "title": "千与千寻",
                "poster_url": "https://image.tmdb.org/t/p/w500/39wmItIWsg5sZMyRUHLkWBcuVCM.jpg",
                "director": "宫崎骏",
                "actors": "柊瑠美, 入野自由, 夏木真理",
                "year": 2001,
                "douban_rating": 9.4,
                "source": "tmdb"
            },
            {
                "douban_id": "1291560",
                "title": "辛德勒的名单",
                "poster_url": "https://image.tmdb.org/t/p/w500/sF1U4EUQS8YHUYjNl3pMGNIQyr0.jpg",
                "director": "史蒂文·斯皮尔伯格",
                "actors": "连姆·尼森, 本·金斯利, 拉尔夫·费因斯",
                "year": 1993,
                "douban_rating": 9.5,
                "source": "tmdb"
            },
            {
                "douban_id": "3541415",
                "title": "盗梦空间",
                "poster_url": "https://image.tmdb.org/t/p/w500/oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg",
                "director": "克里斯托弗·诺兰",
                "actors": "莱昂纳多·迪卡普里奥, 约瑟夫·高登-莱维特, 艾伦·佩吉",
                "year": 2010,
                "douban_rating": 9.3,
                "source": "tmdb"
            },
            {
                "douban_id": "1291571",
                "title": "忠犬八公的故事",
                "poster_url": "https://image.tmdb.org/t/p/w500/6vShfCtvgdF0uEwL0gJY9fRXqM9.jpg",
                "director": "莱塞·霍尔斯道姆",
                "actors": "理查·基尔, 琼·艾伦, 萨拉·罗默尔",
                "year": 2009,
                "douban_rating": 9.4,
                "source": "tmdb"
            },
            {
                "douban_id": "1291546",
                "title": "海上钢琴师",
                "poster_url": "https://image.tmdb.org/t/p/w500/3aMUkMM3cXQz2vLSzSpvz1IUn4e.jpg",
                "director": "朱塞佩·托纳多雷",
                "actors": "蒂姆·罗斯, 比尔·努梅兰迪, 梅兰尼·蒂埃里",
                "year": 1998,
                "douban_rating": 9.3,
                "source": "tmdb"
            },
            {
                "douban_id": "1291549",
                "title": "机器人总动员",
                "poster_url": "https://image.tmdb.org/t/p/w500/9bf5TVhqgLqHzl2xEVCgSPh2mCP.jpg",
                "director": "安德鲁·斯坦顿",
                "actors": "本·贝尔特, 艾丽莎·奈特, 杰夫·格尔林",
                "year": 2008,
                "douban_rating": 9.3,
                "source": "tmdb"
            },
            {
                "douban_id": "1292620",
                "title": "星际穿越",
                "poster_url": "https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
                "director": "克里斯托弗·诺兰",
                "actors": "马修·麦康纳, 安妮·海瑟薇, 杰西卡·查斯坦",
                "year": 2014,
                "douban_rating": 9.4,
                "source": "tmdb"
            },
            {
                "douban_id": "1292001",
                "title": "楚门的世界",
                "poster_url": "https://image.tmdb.org/t/p/w500/pnmS3Z3KQZl553mk7C9XTTq2wDj.jpg",
                "director": "彼得·威尔",
                "actors": "金·凯瑞, 劳拉·琳妮, 诺亚·艾默里奇",
                "year": 1998,
                "douban_rating": 9.3,
                "source": "tmdb"
            },
            {
                "douban_id": "1292402",
                "title": "放牛班的春天",
                "poster_url": "https://image.tmdb.org/t/p/w500/3OmwCswPoiCR7f6u9MXyOhPq7BL.jpg",
                "director": "克里斯托夫·巴拉蒂",
                "actors": "热拉尔·朱尼奥, 弗朗索瓦·贝莱昂, 凯德·麦拉德",
                "year": 2004,
                "douban_rating": 9.3,
                "source": "tmdb"
            },
            {
                "douban_id": "1291828",
                "title": "疯狂动物城",
                "poster_url": "https://image.tmdb.org/t/p/w500/sM33SANuLFrXW3dBMYvGethSwSw.jpg",
                "director": "拜伦·霍华德, 瑞奇·摩尔",
                "actors": "金妮弗·古德温, 杰森·贝特曼, 夏奇拉",
                "year": 2016,
                "douban_rating": 9.2,
                "source": "tmdb"
            },
            {
                "douban_id": "1291865",
                "title": "龙猫",
                "poster_url": "https://image.tmdb.org/t/p/w500/rtGDOeG9LzoerkDGZF9dnVeLppL.jpg",
                "director": "宫崎骏",
                "actors": "日高法子, 岛本须美, 北林谷嵩",
                "year": 1988,
                "douban_rating": 9.2,
                "source": "tmdb"
            },
            {
                "douban_id": "1291565",
                "title": "教父",
                "poster_url": "https://image.tmdb.org/t/p/w500/3bhkrj58Vber6sGDY1Wg7dP0SeL.jpg",
                "director": "弗朗西斯·福特·科波拉",
                "actors": "马龙·白兰度, 阿尔·帕西诺, 詹姆斯·凯恩",
                "year": 1972,
                "douban_rating": 9.2,
                "source": "tmdb"
            },
            {
                "douban_id": "1291583",
                "title": "大话西游之大圣娶亲",
                "poster_url": "https://image.tmdb.org/t/p/w500/pFft7uH3CKBxJTrdBzX5MV9yHM0.jpg",
                "director": "刘镇伟",
                "actors": "周星驰, 朱茵, 莫文蔚",
                "year": 1995,
                "douban_rating": 9.2,
                "source": "tmdb"
            },
            {
                "douban_id": "1297181",
                "title": "飞屋环游记",
                "poster_url": "https://image.tmdb.org/t/p/w500/lNyLSOKMMeUPr1RsL4KcRuIXwHt.jpg",
                "director": "皮特·多克特, 鲍勃·彼德森",
                "actors": "爱德华·阿斯纳, 乔丹·长井, 鲍勃·彼德森",
                "year": 2009,
                "douban_rating": 9.1,
                "source": "tmdb"
            },
            {
                "douban_id": "1292223",
                "title": "蝙蝠侠：黑暗骑士",
                "poster_url": "https://image.tmdb.org/t/p/w500/3cxkZ8891o5yy6n6t0r2RbLKH4G.jpg",
                "director": "克里斯托弗·诺兰",
                "actors": "克里斯蒂安·贝尔, 希斯·莱杰, 艾伦·艾克哈特",
                "year": 2008,
                "douban_rating": 9.2,
                "source": "tmdb"
            },
            {
                "douban_id": "1295398",
                "title": "倩女幽魂",
                "poster_url": "https://image.tmdb.org/t/p/w500/c0jXWmxVi0icV3cKBrLgUpr7blB.jpg",
                "director": "程小东",
                "actors": "张国荣, 王祖贤, 午马",
                "year": 1987,
                "douban_rating": 9.0,
                "source": "tmdb"
            },
            {
                "douban_id": "1296736",
                "title": "蝴蝶效应",
                "poster_url": "https://image.tmdb.org/t/p/w500/3iah4TK9lz7zXTdYjLv1WQ7VHip.jpg",
                "director": "埃里克·布雷斯, J·麦凯伊·格鲁伯",
                "actors": "艾什顿·库奇, 艾米·斯马特, 凯文·施密特",
                "year": 2004,
                "douban_rating": 8.8,
                "source": "tmdb"
            },
            {
                "douban_id": "1298070",
                "title": "无间道",
                "poster_url": "https://image.tmdb.org/t/p/w500/rgjemB3J3CZvbfYGJqfx0jGtyyP.jpg",
                "director": "刘伟强, 麦兆辉",
                "actors": "刘德华, 梁朝伟, 黄秋生",
                "year": 2002,
                "douban_rating": 9.1,
                "source": "tmdb"
            },
            {
                "douban_id": "1291581",
                "title": "天空之城",
                "poster_url": "https://image.tmdb.org/t/p/w500/4DsDE7E7YiFhprajvLJLF3B0y8R.jpg",
                "director": "宫崎骏",
                "actors": "森田梅代子, 田中裕子, 小松和武",
                "year": 1986,
                "douban_rating": 9.1,
                "source": "tmdb"
            }
        ]

        for movie_data in test_movies:
            movie = Movie(**movie_data)
            db.add(movie)

        db.commit()
        print(f"添加了 {len(test_movies)} 部电影到数据库")
    else:
        print(f"数据库中已有 {db.query(Movie).count()} 部电影")
finally:
    db.close()
