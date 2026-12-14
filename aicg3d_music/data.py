# -*- coding: utf-8 -*-
"""AICG3D 音乐知识库：曲风 / 乐器 / 人声 / 情绪 / 制作质感 等维度。

每个维度都是 (中文显示名, 模型识别标签) 的列表，界面全中文，输出给模型的标签为英文，
避免模型对中文标签理解偏差。需要增删风格时只改本文件即可。
"""

# ---------------------------------------------------------------- 曲风
GENRES = [
    ("流行 Pop", "Pop"),
    ("流行摇滚 Pop Rock", "Pop Rock"),
    ("摇滚 Rock", "Rock"),
    ("独立摇滚 Indie Rock", "Indie Rock"),
    ("金属 Metal", "Metal"),
    ("朋克 Punk", "Punk"),
    ("民谣 Folk", "Folk"),
    ("中国风 Guofeng", "Guofeng"),
    ("国乐 Chinese Traditional", "Chinese Traditional"),
    ("爵士 Jazz", "Jazz"),
    ("蓝调 Blues", "Blues"),
    ("灵魂乐 Soul", "Soul"),
    ("放克 Funk", "Funk"),
    ("节奏布鲁斯 R&B", "R&B"),
    ("嘻哈说唱 Hip-Hop", "Hip-Hop"),
    ("陷阱说唱 Trap", "Trap"),
    ("电子 Electronic", "Electronic"),
    ("电子舞曲 EDM", "EDM"),
    ("浩室 House", "House"),
    ("科技舞曲 Techno", "Techno"),
    ("合成器浪潮 Synthwave", "Synthwave"),
    ("城市流行 City Pop", "City Pop"),
    ("迪斯科 Disco", "Disco"),
    ("雷鬼 Reggae", "Reggae"),
    ("拉丁 Latin", "Latin"),
    ("乡村 Country", "Country"),
    ("古典 Classical", "Classical"),
    ("管弦乐 Orchestral", "Orchestral"),
    ("电影配乐 Cinematic Score", "Cinematic Score"),
    ("氛围 Ambient", "Ambient"),
    ("低保真 Lo-Fi", "Lo-Fi"),
    ("新世纪 New Age", "New Age"),
    ("福音 Gospel", "Gospel"),
    ("儿童音乐 Children", "Children's Music"),
    ("音乐剧 Musical Theatre", "Musical Theatre"),
    ("后摇 Post-Rock", "Post-Rock"),
    ("梦幻流行 Dream Pop", "Dream Pop"),
    ("中国戏曲 Chinese Opera", "Chinese Opera"),
]

# ---------------------------------------------------------------- 细分风格
SUBGENRES = [
    ("无（不指定）", ""),
    ("抒情慢歌 Ballad", "Ballad"),
    ("舞曲流行 Dance Pop", "Dance Pop"),
    ("合成器流行 Synth Pop", "Synth Pop"),
    ("电子流行 Electropop", "Electropop"),
    ("独立流行 Indie Pop", "Indie Pop"),
    ("千禧流行 2000s Pop", "2000s Pop"),
    ("青少年流行 Teen Pop", "Teen Pop"),
    ("另类摇滚 Alternative Rock", "Alternative Rock"),
    ("硬摇滚 Hard Rock", "Hard Rock"),
    ("后摇 Post-Rock", "Post-Rock"),
    ("车库摇滚 Garage Rock", "Garage Rock"),
    ("民谣摇滚 Folk Rock", "Folk Rock"),
    ("力量金属 Power Metal", "Power Metal"),
    ("流行朋克 Pop Punk", "Pop Punk"),
    ("老派嘻哈 Boom Bap", "Boom Bap"),
    ("云说唱 Cloud Rap", "Cloud Rap"),
    ("情绪说唱 Emo Rap", "Emo Rap"),
    ("深屋 Deep House", "Deep House"),
    ("科技浩室 Tech House", "Tech House"),
    ("前卫浩室 Progressive House", "Progressive House"),
    ("回响贝斯 Dubstep", "Dubstep"),
    ("鼓打贝斯 Drum and Bass", "Drum and Bass"),
    ("未来贝斯 Future Bass", "Future Bass"),
    ("蒸汽波 Vaporwave", "Vaporwave"),
    ("8位音乐 8-bit", "Chiptune"),
    ("波萨诺瓦 Bossa Nova", "Bossa Nova"),
    ("摇摆爵士 Swing Jazz", "Swing Jazz"),
    ("冷爵士 Cool Jazz", "Cool Jazz"),
    ("融合爵士 Fusion Jazz", "Fusion Jazz"),
    ("三角洲蓝调 Delta Blues", "Delta Blues"),
    ("新灵魂 Neo-Soul", "Neo-Soul"),
    ("摩城灵魂 Motown Soul", "Motown Soul"),
    ("传统器乐 Chinese Instrumental", "Chinese Instrumental"),
    ("武侠风 Wuxia Score", "Wuxia Score"),
    ("仙侠风 Xianxia Score", "Xianxia Score"),
    ("民歌改编 Folk Adaptation", "Folk Adaptation"),
    ("影视叙事 Cinematic Narrative", "Cinematic Narrative"),
    ("预告片配乐 Trailer Music", "Trailer Music"),
    ("史诗管弦 Epic Orchestral", "Epic Orchestral"),
    ("室内乐 Chamber Music", "Chamber Music"),
    ("钢琴独奏 Piano Solo", "Piano Solo"),
    ("吉他独奏 Guitar Solo", "Guitar Solo"),
    ("黑暗氛围 Dark Ambient", "Dark Ambient"),
    ("学习低保真 Study Lo-Fi", "Study Lo-Fi"),
    ("爵士嘻哈 Jazz Hop", "Jazz Hop"),
    ("童声合唱 Children's Choir", "Children's Choir"),
    ("演歌式抒情 Enka Ballad", "Enka Ballad"),
]

# ---------------------------------------------------------------- 融合风格
FUSIONS = [
    ("无（不融合）", ""),
    ("民乐电子 Chinese Folk Electronic", "Chinese Folk Electronic"),
    ("古风电子 Guofeng Electronic", "Guofeng Electronic"),
    ("摇滚管弦 Rock Orchestra", "Rock Orchestra"),
    ("交响金属 Symphonic Metal", "Symphonic Metal"),
    ("爵士放克 Jazz Funk", "Jazz Funk"),
    ("说唱爵士 Hip-Hop Jazz", "Hip-Hop Jazz"),
    ("电子民谣 Electro Folk", "Electro Folk"),
    ("城市流行爵士 City Pop Jazz", "City Pop Jazz"),
    ("雷鬼流行 Reggae Pop", "Reggae Pop"),
    ("拉丁爵士 Latin Jazz", "Latin Jazz"),
    ("蓝调摇滚 Blues Rock", "Blues Rock"),
    ("乡村流行 Country Pop", "Country Pop"),
    ("灵魂放克 Soul Funk", "Soul Funk"),
    ("迷幻流行 Psychedelic Pop", "Psychedelic Pop"),
    ("电子摇滚 Electronic Rock", "Electronic Rock"),
    ("交响摇滚 Symphonic Rock", "Symphonic Rock"),
    ("后摇电子 Post-Rock Electronic", "Post-Rock Electronic"),
    ("氛围爵士 Ambient Jazz", "Ambient Jazz"),
    ("中国风说唱 Guofeng Rap", "Guofeng Rap"),
    ("戏曲流行 Opera Pop", "Opera Pop"),
    ("管弦电子 Orchestral Electronic", "Orchestral Electronic"),
    ("未来灵魂 Future Soul", "Future Soul"),
    ("蒸汽爵士 Vapor Jazz", "Vapor Jazz"),
]

# ---------------------------------------------------------------- 人声编制
VOCALS = [
    ("纯音乐（无人声）", "Instrumental"),
    ("男声 male vocal", "male vocal"),
    ("女声 female vocal", "female vocal"),
    ("男女对唱 male and female duet", "male and female duet"),
    ("合唱团 choir", "choir"),
    ("童声 child vocal", "child vocal"),
    ("说唱人声 rap vocal", "rap vocal"),
    ("念白 spoken word", "spoken word"),
    ("低语 whisper vocal", "whisper vocal"),
    ("和声人声 harmonized vocals", "harmonized vocals"),
    ("群体呼喊 gang vocals", "gang vocals"),
]

# ---------------------------------------------------------------- 人声音色
TEXTURES = [
    ("不指定", ""),
    ("清澈 clear", "clear vocal"),
    ("气声 breathy", "breathy vocal"),
    ("沙哑 raspy", "raspy vocal"),
    ("高亢 powerful", "powerful vocal"),
    ("低沉 deep", "deep vocal"),
    ("甜美 sweet", "sweet vocal"),
    ("空灵 ethereal", "ethereal vocal"),
    ("沧桑 weathered", "weathered vocal"),
    ("慵懒 laid-back", "laid-back vocal"),
    ("明亮 bright", "bright vocal"),
]

# ---------------------------------------------------------------- 乐器
LEAD_INSTRUMENTS = [
    ("不指定", ""),
    ("钢琴 piano", "piano"),
    ("电钢琴 electric piano", "electric piano"),
    ("原声吉他 acoustic guitar", "acoustic guitar"),
    ("电吉他 electric guitar", "electric guitar"),
    ("失真吉他 distorted guitar", "distorted guitar"),
    ("贝斯 bass guitar", "bass guitar"),
    ("合成器贝斯 synth bass", "synth bass"),
    ("主音合成器 lead synth", "lead synth"),
    ("弦乐群 strings", "strings"),
    ("小提琴 violin", "violin"),
    ("大提琴 cello", "cello"),
    ("二胡 erhu", "erhu"),
    ("古筝 guzheng", "guzheng"),
    ("琵琶 pipa", "pipa"),
    ("笛子 bamboo flute", "bamboo flute"),
    ("箫 xiao flute", "xiao flute"),
    ("唢呐 suona", "suona"),
    ("扬琴 yangqin", "yangqin"),
    ("笙 sheng", "sheng"),
    ("手风琴 accordion", "accordion"),
    ("口琴 harmonica", "harmonica"),
    ("长笛 flute", "flute"),
    ("单簧管 clarinet", "clarinet"),
    ("萨克斯 saxophone", "saxophone"),
    ("小号 trumpet", "trumpet"),
    ("长号 trombone", "trombone"),
    ("管风琴 organ", "organ"),
    ("马林巴 marimba", "marimba"),
    ("竖琴 harp", "harp"),
    ("钟琴 glockenspiel", "glockenspiel"),
    ("尺八 shakuhachi", "shakuhachi"),
    ("陶笛 ocarina", "ocarina"),
    ("尤克里里 ukulele", "ukulele"),
    ("班卓琴 banjo", "banjo"),
    ("曼陀林 mandolin", "mandolin"),
    ("手碟 handpan", "handpan"),
    ("卡林巴 kalimba", "kalimba"),
    ("黑胶打碟 vinyl scratch", "vinyl scratch"),
    ("电子音色 electronic texture", "electronic texture"),
]

AUX_INSTRUMENTS = [
    ("无", ""),
    ("架子鼓 acoustic drums", "acoustic drums"),
    ("电子鼓 electronic drums", "electronic drums"),
    ("808 鼓组 808 drums", "808 drums"),
    ("手鼓 percussion", "percussion"),
    ("铃鼓 tambourine", "tambourine"),
    ("沙锤 shaker", "shaker"),
    ("定音鼓 timpani", "timpani"),
    ("军鼓 snare", "snare"),
    ("拍手 claps", "claps"),
    ("响指 finger snaps", "finger snaps"),
    ("贝斯 bass guitar", "bass guitar"),
    ("合成器铺底 synth pad", "synth pad"),
    ("氛围音效 ambient texture", "ambient texture"),
    ("弦乐铺底 string pad", "string pad"),
    ("电钢琴 electric piano", "electric piano"),
    ("钢琴 piano", "piano"),
    ("原声吉他 acoustic guitar", "acoustic guitar"),
    ("电吉他 electric guitar", "electric guitar"),
    ("放克吉他 funk guitar", "funk guitar"),
    ("扫弦木吉他 strummed guitar", "strummed acoustic guitar"),
    ("琶音合成器 arpeggiated synth", "arpeggiated synth"),
    ("老唱片噪声 vinyl crackle", "vinyl crackle"),
    ("雨声 rain sound", "rain sound"),
    ("海浪 ocean waves", "ocean waves"),
    ("城市环境声 city ambience", "city ambience"),
    ("人声哼唱 hummed vocals", "hummed vocals"),
    ("和声垫 harmony pad", "harmony pad"),
    ("管风琴 organ", "organ"),
    ("大提琴 cello", "cello"),
    ("小提琴 violin", "violin"),
    ("二胡 erhu", "erhu"),
    ("古筝 guzheng", "guzheng"),
    ("琵琶 pipa", "pipa"),
    ("笛子 bamboo flute", "bamboo flute"),
    ("中国大鼓 Chinese drum", "Chinese big drum"),
    ("锣 gong", "gong"),
    ("木鱼 wooden fish", "wooden fish"),
    ("三味线 shamisen", "shamisen"),
    ("太鼓 taiko", "taiko"),
    ("非洲鼓 djembe", "djembe"),
    ("康加鼓 conga", "conga"),
    ("鼓刷 brush drums", "brush drums"),
    ("超低合成贝斯 sub bass", "sub bass"),
    ("失真合成器 distorted synth", "distorted synth"),
    ("铃声 bell", "bell"),
]

RHYTHMS = [
    ("不指定", ""),
    ("无鼓（纯旋律）", "drumless"),
    ("原声鼓组", "acoustic drum kit"),
    ("电子鼓组", "electronic drum kit"),
    ("808 低鼓", "808 bass and drums"),
    ("手鼓打击乐", "percussion only"),
    ("半速律动", "half-time drums"),
    ("军鼓行进", "marching snare"),
    ("中国大鼓", "Chinese big drum"),
    ("太鼓阵", "taiko ensemble"),
]

# ---------------------------------------------------------------- 情绪 / 律动 / 制作 / 年代 / 空间
MOODS = [
    ("欢快 upbeat", "upbeat"),
    ("温柔 gentle", "gentle"),
    ("治愈 healing", "healing"),
    ("浪漫 romantic", "romantic"),
    ("忧伤 melancholy", "melancholy"),
    ("悲壮 tragic", "tragic"),
    ("热血 passionate", "passionate"),
    ("愤怒 angry", "angry"),
    ("神秘 mysterious", "mysterious"),
    ("空灵 ethereal", "ethereal"),
    ("梦幻 dreamy", "dreamy"),
    ("忧郁 blue", "blue mood"),
    ("怀旧 nostalgic", "nostalgic"),
    ("孤独 lonely", "lonely"),
    ("希望 hopeful", "hopeful"),
    ("史诗 epic", "epic"),
    ("紧张 tense", "tense"),
    ("悬疑 eerie", "eerie"),
    ("庄严 solemn", "solemn"),
    ("慵懒 chill", "chill"),
    ("俏皮 playful", "playful"),
    ("力量感 powerful", "powerful"),
    ("思念 longing", "longing"),
    ("自由 free", "free"),
    ("禅意 zen", "zen"),
    ("温暖 warm", "warm"),
]

GROOVES = [
    ("不指定", ""),
    ("四拍 four-on-the-floor", "four-on-the-floor"),
    ("摇摆 swing", "swing groove"),
    ("沙弗 shuffle", "shuffle groove"),
    ("半速 half-time", "half-time groove"),
    ("碎拍 breakbeat", "breakbeat"),
    ("波萨 bossa nova", "bossa nova groove"),
    ("行进 march", "march groove"),
    ("圆舞曲 waltz", "waltz groove"),
    ("拉丁律动 latin groove", "latin groove"),
    ("放克律动 funk groove", "funk groove"),
    ("嘻哈律动 hip-hop groove", "hip-hop groove"),
    ("固定八分 steady eighths", "steady eighth notes"),
]

PRODUCTIONS = [
    ("不指定", ""),
    ("精致 polished", "polished production"),
    ("粗糙 raw", "raw production"),
    ("复古模拟 analog tape", "analog tape warmth"),
    ("低保真 lo-fi", "lo-fi production"),
    ("宽阔电影感 wide cinematic", "wide cinematic mix"),
    ("贴身干声 dry intimate", "dry intimate mix"),
    ("大厅混响 big hall reverb", "big hall reverb"),
    ("音墙 wall of sound", "wall of sound"),
    ("现代流行 modern pop", "modern pop production"),
    ("80 年代复古 80s retro", "80s retro production"),
    ("90 年代磁带 90s tape", "90s tape sound"),
    ("现场录音 live recording", "live recording"),
    ("电子干净 clean digital", "clean digital production"),
    ("颗粒质感 gritty texture", "gritty texture"),
    ("大动态 dynamic range", "wide dynamic range"),
    ("单声道复古 mono vintage", "mono vintage mix"),
    ("沉浸空间 immersive spatial", "immersive spatial mix"),
    ("电台压缩 radio compressed", "radio compressed mix"),
]

ERAS = [
    ("不限", ""),
    ("1950 年代", "1950s style"),
    ("1960 年代", "1960s style"),
    ("1970 年代", "1970s style"),
    ("1980 年代", "1980s style"),
    ("1990 年代", "1990s style"),
    ("2000 年代", "2000s style"),
    ("2010 年代", "2010s style"),
    ("2020 年代", "2020s style"),
    ("未来感 futuristic", "futuristic sound"),
]

SPACES = [
    ("不指定", ""),
    ("干声近场 close and dry", "close and dry"),
    ("小房间 small room", "small room ambience"),
    ("录音棚 studio", "studio room"),
    ("音乐厅 concert hall", "concert hall"),
    ("教堂 cathedral", "cathedral reverb"),
    ("户外旷野 open air", "open air space"),
    ("太空感 outer space", "outer space ambience"),
    ("地下俱乐部 club", "underground club"),
]

# ---------------------------------------------------------------- 语言 / 调性 / 拍号
LANGUAGES = [
    ("中文（zh）", "zh"),
    ("英文（en）", "en"),
    ("粤语（yue）", "yue"),
    ("日文（ja）", "ja"),
    ("韩文（ko）", "ko"),
    ("西班牙语（es）", "es"),
    ("法语（fr）", "fr"),
    ("德语（de）", "de"),
    ("俄语（ru）", "ru"),
    ("葡萄牙语（pt）", "pt"),
    ("意大利语（it）", "it"),
    ("阿拉伯语（ar）", "ar"),
    ("泰语（th）", "th"),
    ("越南语（vi）", "vi"),
    ("印尼语（id）", "id"),
    ("印地语（hi）", "hi"),
    ("土耳其语（tr）", "tr"),
    ("荷兰语（nl）", "nl"),
    ("波兰语（pl）", "pl"),
    ("瑞典语（sv）", "sv"),
    ("丹麦语（da）", "da"),
    ("挪威语（no）", "no"),
    ("芬兰语（fi）", "fi"),
    ("捷克语（cs）", "cs"),
    ("罗马尼亚语（ro）", "ro"),
    ("匈牙利语（hu）", "hu"),
    ("希腊语（el）", "el"),
    ("希伯来语（he）", "he"),
    ("乌克兰语（uk）", "uk"),
    ("波斯语（fa）", "fa"),
    ("无演唱（instrumental）", "instrumental"),
]

_KEYS = ["C", "C#", "Db", "D", "D#", "Eb", "E", "F", "F#", "Gb", "G", "G#", "Ab", "A", "A#", "Bb", "B"]
KEYSCALES = [f"{k} 大调" for k in _KEYS] + [f"{k} 小调" for k in _KEYS]

TIME_SIGNATURES = ["4/4", "3/4", "2/4", "6/8"]

# ---------------------------------------------------------------- 各类曲风默认 BPM（自动匹配用）
GENRE_BPM = {
    "Pop": 100, "Pop Rock": 120, "Rock": 128, "Indie Rock": 120, "Metal": 160, "Punk": 170,
    "Folk": 90, "Guofeng": 80, "Chinese Traditional": 72, "Jazz": 110, "Blues": 88, "Soul": 96,
    "Funk": 108, "R&B": 92, "Hip-Hop": 88, "Trap": 140, "Electronic": 120, "EDM": 128,
    "House": 124, "Techno": 132, "Synthwave": 110, "City Pop": 112, "Disco": 118, "Reggae": 78,
    "Latin": 100, "Country": 104, "Classical": 76, "Orchestral": 84, "Cinematic Score": 72,
    "Ambient": 68, "Lo-Fi": 80, "New Age": 70, "Gospel": 84, "Children's Music": 100,
    "Musical Theatre": 96, "Post-Rock": 92, "Dream Pop": 92, "Chinese Opera": 76,
}

# ---------------------------------------------------------------- 配方（一键成套）
# key 必须与上面各维度的 tag 对应；值为空串表示该维度不出现在描述里。
PRESETS = {
    "自定义": {},   # 占位：选它表示不用配方，按手选参数走
    "流行热单": {
        "genre": "Pop", "subgenre": "Dance Pop", "fusion": "", "vocal": "female vocal",
        "texture": "bright vocal", "lead": "piano", "aux1": "synth pad", "aux2": "electronic drums",
        "rhythm": "electronic drum kit", "mood": "upbeat", "groove": "four-on-the-floor",
        "production": "modern pop production", "era": "2020s style", "space": "wide cinematic mix",
        "bpm": 104,
    },
    "国风叙事": {
        "genre": "Guofeng", "subgenre": "Wuxia Score", "fusion": "Guofeng Electronic",
        "vocal": "female vocal", "texture": "ethereal vocal", "lead": "guzheng",
        "aux1": "strings", "aux2": "Chinese big drum", "rhythm": "Chinese big drum",
        "mood": "epic", "groove": "", "production": "wide cinematic mix", "era": "",
        "space": "concert hall", "bpm": 80,
    },
    "电影配乐": {
        "genre": "Cinematic Score", "subgenre": "Epic Orchestral", "fusion": "Orchestral Electronic",
        "vocal": "choir", "texture": "", "lead": "strings", "aux1": "timpani",
        "aux2": "ambient texture", "rhythm": "", "mood": "epic", "groove": "",
        "production": "wide cinematic mix", "era": "", "space": "concert hall", "bpm": 76,
    },
    "电子舞曲": {
        "genre": "EDM", "subgenre": "Future Bass", "fusion": "", "vocal": "female vocal",
        "texture": "clear vocal", "lead": "lead synth", "aux1": "synth bass",
        "aux2": "electronic drums", "rhythm": "electronic drum kit", "mood": "passionate",
        "groove": "four-on-the-floor", "production": "modern pop production", "era": "2020s style",
        "space": "wide cinematic mix", "bpm": 128,
    },
    "摇滚现场": {
        "genre": "Rock", "subgenre": "Alternative Rock", "fusion": "", "vocal": "male vocal",
        "texture": "raspy vocal", "lead": "electric guitar", "aux1": "bass guitar",
        "aux2": "acoustic drums", "rhythm": "acoustic drum kit", "mood": "passionate",
        "groove": "", "production": "live recording", "era": "1990s style", "space": "studio room",
        "bpm": 138,
    },
    "说唱 Trap": {
        "genre": "Hip-Hop", "subgenre": "Trap", "fusion": "", "vocal": "rap vocal",
        "texture": "deep vocal", "lead": "808 drums", "aux1": "sub bass", "aux2": "ambient texture",
        "rhythm": "808 bass and drums", "mood": "angry", "groove": "hip-hop groove",
        "production": "gritty texture", "era": "2020s style", "space": "close and dry", "bpm": 140,
    },
    "治愈钢琴": {
        "genre": "Ambient", "subgenre": "Piano Solo", "fusion": "", "vocal": "Instrumental",
        "texture": "", "lead": "piano", "aux1": "string pad", "aux2": "",
        "rhythm": "drumless", "mood": "healing", "groove": "", "production": "dry intimate mix",
        "era": "", "space": "small room ambience", "bpm": 68,
    },
    "LoFi 学习": {
        "genre": "Lo-Fi", "subgenre": "Study Lo-Fi", "fusion": "Jazz Hop", "vocal": "Instrumental",
        "texture": "", "lead": "electric piano", "aux1": "vinyl crackle", "aux2": "brush drums",
        "rhythm": "acoustic drum kit", "mood": "chill", "groove": "swing groove",
        "production": "lo-fi production", "era": "1990s style", "space": "small room ambience",
        "bpm": 80,
    },
    "爵士小酒馆": {
        "genre": "Jazz", "subgenre": "Swing Jazz", "fusion": "Jazz Funk", "vocal": "female vocal",
        "texture": "breathy vocal", "lead": "saxophone", "aux1": "bass guitar",
        "aux2": "brush drums", "rhythm": "acoustic drum kit", "mood": "chill", "groove": "swing groove",
        "production": "live recording", "era": "1950s style", "space": "underground club", "bpm": 108,
    },
    "城市流行": {
        "genre": "City Pop", "subgenre": "Synth Pop", "fusion": "City Pop Jazz", "vocal": "female vocal",
        "texture": "sweet vocal", "lead": "electric piano", "aux1": "synth bass",
        "aux2": "funk guitar", "rhythm": "electronic drum kit", "mood": "romantic",
        "groove": "steady eighth notes", "production": "80s retro production", "era": "1980s style",
        "space": "wide cinematic mix", "bpm": 112,
    },
    "童声合唱": {
        "genre": "Children's Music", "subgenre": "Children's Choir", "fusion": "",
        "vocal": "child vocal", "texture": "clear vocal", "lead": "piano", "aux1": "glockenspiel",
        "aux2": "strings", "rhythm": "drumless", "mood": "warm", "groove": "",
        "production": "polished production", "era": "", "space": "concert hall", "bpm": 96,
    },
    "古风摇滚": {
        "genre": "Rock", "subgenre": "", "fusion": "Guofeng Rap", "vocal": "male vocal",
        "texture": "powerful vocal", "lead": "erhu", "aux1": "distorted guitar",
        "aux2": "Chinese big drum", "rhythm": "Chinese big drum", "mood": "passionate",
        "groove": "", "production": "gritty texture", "era": "", "space": "concert hall", "bpm": 132,
    },
    "史诗预告片": {
        "genre": "Orchestral", "subgenre": "Trailer Music", "fusion": "Symphonic Metal",
        "vocal": "choir", "texture": "powerful vocal", "lead": "strings", "aux1": "timpani",
        "aux2": "Chinese big drum", "rhythm": "", "mood": "epic", "groove": "march groove",
        "production": "wall of sound", "era": "", "space": "cathedral reverb", "bpm": 90,
    },
}


def to_map(items):
    """(中文, 标签) 列表 -> {中文: 标签}"""
    return {label: tag for label, tag in items}


def labels(items):
    return [label for label, _ in items]


_CN_BY_TAG = {}
for _pool in (GENRES, SUBGENRES, FUSIONS, VOCALS, TEXTURES, LEAD_INSTRUMENTS, AUX_INSTRUMENTS,
              RHYTHMS, MOODS, GROOVES, PRODUCTIONS, ERAS, SPACES):
    for _label, _tag in _pool:
        if _tag:
            _CN_BY_TAG.setdefault(_tag, _label.split(" ")[0])


def cn_of(tag):
    """英文标签 -> 中文短名（用于描述式输出与摘要）。"""
    return _CN_BY_TAG.get(tag, tag)


GENRE_MAP = to_map(GENRES)
SUBGENRE_MAP = to_map(SUBGENRES)
FUSION_MAP = to_map(FUSIONS)
VOCAL_MAP = to_map(VOCALS)
TEXTURE_MAP = to_map(TEXTURES)
LEAD_MAP = to_map(LEAD_INSTRUMENTS)
AUX_MAP = to_map(AUX_INSTRUMENTS)
RHYTHM_MAP = to_map(RHYTHMS)
MOOD_MAP = to_map(MOODS)
GROOVE_MAP = to_map(GROOVES)
PRODUCTION_MAP = to_map(PRODUCTIONS)
ERA_MAP = to_map(ERAS)
SPACE_MAP = to_map(SPACES)
LANGUAGE_MAP = to_map(LANGUAGES)


def keyscale_tag(label):
    """'C 大调' -> 'C major'；'F# 小调' -> 'F# minor'"""
    label = (label or "").strip()
    if not label:
        return "C major"
    parts = label.split()
    root = parts[0] if parts else "C"
    return f"{root} {'minor' if '小调' in label else 'major'}"


def language_code(label):
    return LANGUAGE_MAP.get(label, "zh")
