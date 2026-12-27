"""Food first: the base holds things (foods, sources, compounds, stimuli), never adjectives.
Quality words that sat in the base are taken out (they are words of a language), 'coffee bitterness' becomes coffee with a link to bitter,
a food filed twice becomes one node with a link to its second sense, and everyday foods and dishes come from data/foods/*.txt."""
import json, os, re, collections, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(R, 'data', 'foods')
CODE = dict(sw='ax00', so='ax01', bi='ax02', sa='ax03', um='ax04', metal='ax06', st='ax07', alk='ax09', ho='ax10', ti='ax12', cool='ax14', fizz='ax16', cold='ax17', hot='ax18', fa='ax19', dryt='ax21', ju='ax22', sl='ax23', waxy='ax24', mepow='ax25',
 crunchy='ax27', cr='ax27', fl='ax28', sp='ax29', ch='ax30', sk='ax31', vi='ax32', ge='ax33', fib='ax34', gr='ax35', me='ax36', ai='ax37', sm='ax38', mel='ax39', bu='ax41', str='ax42', ci='ax44', berry='ax45', trop='ax46', pome='ax47', dry='ax48',
 flower='ax49', green='ax50', leaf='ax50', herb='ax51', veg='ax52', corn='ax52', earth='ax53', mush='ax53', wood='ax54', swsp='ax55', spice='ax56', nut='ax57', bake='ax58', cara='ax59', dairy='ax60', ferm='ax61', meat='ax62', smoke='ax63', sea='ax64')
CODE['as'] = 'ax20'; CODE['hot'] = 'ax18'
# whole subfamilies whose entries describe a quality, not a thing (compounds in them stay)
QUAL = 'ax00.s2 ax01.s3 ax02.s2 ax03.s2 ax04.s2 ax10.s1 ax10.s2 ax12.s1 ax14.s1 ax16.s1 ax17.s0 ax18.s0 ax19.s3 ax20.s1'.split()
DROP = '果酸 发酵酸 倒牙 人工甜味剂余味 牙龈发麻 暖身 余温 刚出锅 体温汤 奶油感 丝滑 干口 蓬松 入口即化 油膜余味 浓汤挂口 粉感花香 青涩 陈年果香 木质茶 木质白兰地 木质玫瑰 还原味 硫化物 刚烤的奶酪'.split()
TO = dict(蜂蜜甜='蜂蜜', 糖浆甜='糖浆', 红糖甜='红糖', 醋酸感='醋', 酸奶酸='酸奶', 青涩酸='未熟水果', 汽水酸='汽水', 泡菜酸='泡菜', 未熟青梅='青梅', 咖啡苦='咖啡', 茶苦='浓茶', 黑巧苦='黑巧克力', 西柚苦='西柚', 焦苦='焦糊', 橄榄苦='橄榄', 腌渍咸='咸菜', 奶酪咸='奶酪',
 火腿咸='火腿', 海味咸='咸鱼', 零食咸='薯片', 蚝油咸='蚝油', 番茄鲜='番茄', 帕玛森鲜='帕玛森', 高汤鲜='高汤', 慢炖高汤='高汤', 菌菇鲜='香菇', 海鲜鲜='虾', 肥皂感='肥皂', 辣椒辣='辣椒', 胡椒辣='黑胡椒', 姜辣='生姜', 蒜辣='生蒜', 花椒麻='花椒', 青花椒麻='青花椒',
 薄荷凉='薄荷', 桉树凉='桉树', 口香糖凉='口香糖', 低剂量肉桂='肉桂', 低剂量姜='生姜', 气泡酒感='气泡酒', 汽水感='汽水', 康普茶气泡='康普茶', 冰沙感='冰沙', 动物脂='动物脂肪', 坚果油='核桃油', 哈喇味='氧化脂肪', 浓茶儿茶素='浓茶', 青香蕉涩='青香蕉', 口红感='口红', 豆沙起沙='红豆沙',
 梨石细胞='梨', 面粉感苹果='苹果', 年糕拉丝='年糕', 糖浆余膜='糖浆', 单宁后感='红酒单宁', 糍粑='糍粑', 霉味='霉菌', 发霉='霉菌', 雪莉果干香='雪莉', 馊味='馊饭', 鱼腥='生鱼', 池塘鱼腥='淡水鱼', 羊膻='羊肉', 蔬菜汤='蔬菜汤')
# same thing under two names (new list or old one): the second becomes the first
REN = {'药苦': ('苦药', 'bitter medicine'), '熟成鲜': ('熟成牛肉', 'dry-aged beef'), '软木塞味': ('软木塞污染的酒', 'corked wine'), '豆腥': ('生黄豆', 'raw soybeans'), '酱油盐': ('酱油盐', 'soy sauce salt'), '碳酸饮料': ('碳酸饮料', 'soft drinks')}
NAMES = {'ax44': ('柑橘', 'Citrus fruit'), 'ax45': ('浆果', 'Berries'), 'ax46': ('热带水果', 'Tropical fruit'), 'ax47': ('核果与仁果', 'Stone and pome fruit'), 'ax48': ('果干', 'Dried fruit'), 'ax49': ('花', 'Flowers'), 'ax50': ('青草与绿叶', 'Grass and green leaves'), 'ax51': ('香草与药草', 'Herbs'),
 'ax52': ('蔬菜', 'Vegetables'), 'ax53': ('菌菇与泥土', 'Mushrooms and earth'), 'ax54': ('木材与树脂', 'Wood and resin'), 'ax55': ('甜香料', 'Sweet spices'), 'ax56': ('辛香料', 'Hot spices'), 'ax57': ('坚果与籽', 'Nuts and seeds'), 'ax58': ('谷物与烘焙', 'Grains and baking'), 'ax59': ('糖与焦糖', 'Sugar and caramel'),
 'ax60': ('奶与奶制品', 'Milk and dairy'), 'ax61': ('发酵食品与酒', 'Fermented foods and alcohol'), 'ax62': ('肉、蛋与动物', 'Meat, eggs and animals'), 'ax63': ('烟与熏制', 'Smoke and smoked foods'), 'ax64': ('海味与矿物', 'Sea and minerals')}
# entries that are smelled, not eaten: whole subfamilies, and single ones elsewhere
SMELL = set('ax44.s4 ax49.s0 ax49.s1 ax49.s2 ax49.s4 ax49.s5 ax50.s0 ax50.s4 ax53.s1 ax53.s3 ax53.s4 ax54.s0 ax54.s1 ax54.s2 ax54.s3 ax54.s4 ax61.s7 ax61.s8 ax62.s4 ax62.s5 ax63.s0 ax63.s2 ax63.s3 ax63.s4 ax64.s3 ax64.s4'.split())
EAT = set('柑橘果醋 柑橘糖 柑橘冰沙 柠檬香茅糖 茉莉花茶 橙花水 玫瑰水 玫瑰糖 玫瑰酱 紫罗兰糖 菊花茶 洛神花 接骨木花 菊花 绿豆汤 豌豆汤 芦荟 盐 矿泉水 气泡水 玫瑰鲜花饼 蜂花粉 发酵面糊 醪液'.split())
NOTEAT = set('柠檬味洗洁精 橙皮精油 果园 落果 果核 瓜藤 西瓜皮 香蕉皮 芒果核 揉碎的叶子 茎秆 绿植 叶绿素 番茄藤 桑叶 竹叶 香草花园 牙膏 猫薄荷 清凉油 风油精 草本漱口水 草本洗发水 草本精油 茶树油 桉叶油 樟脑 中药铺 烂菜叶 菜市场 广藿香 岩兰草 香料市场 香料柜 面包店 咖啡馆 烤箱 热油 糖厂 奶瓶 消毒酒精 酒厂 酒吧 酿酒厂 肉店 腐肉 海洋 海风 海水 海滩 退潮 碘 碘酒 潮湿空气 雾 雨水 雪 湖水 河泥 游泳池 漂白水 海鲜市场 渔港 口红 肥皂 电刺花 花生壳 蜡质苹果皮'.split())
# new names that turned out to be a food the base already has
FOLD = dict(阿夸维特='北欧葛缕子酒', 德裔牛肉卷心菜烤包='内布拉斯加牛肉卷心菜面包', 菜心='油菜', 水果蛋糕='果子蛋糕', 全谷面包='全麦面包', 大麦茶饮='大麦茶', 水煮蛋='煮鸡蛋', 普洱茶='普洱', 白汁='白酱', 甘草软糖='甘草糖', 燕麦='麦片', 奶油意大利面='奶油意面', 煎饺子='煎饺', 骨头汤='骨汤', 西米露='椰汁西米', 韩式红豆刨冰='红豆冰', 油豆腐='炸豆腐', 酸李子酱='格鲁吉亚酸梅酱', 冰糖炖雪梨='冰糖雪梨', 葵花籽酥糖='葵花籽哈尔瓦', 米肠='韩式米肠', 豆豉鲮鱼罐头='豆豉鲮鱼', 里海拟鲤干='俄式咸鱼干', 炒码面='韩式海鲜辣汤面', 生滚鱼片粥='鱼片粥', 松鼠鳜鱼='松鼠桂鱼', 炸生蚝='炸牡蛎', 泰式鱼饼='泰式炸鱼饼', 填饭青口='酿青口', 皮草鲱鱼沙拉='红菜鲱鱼沙拉', 海鲜葱饼='韩式海鲜葱饼', 烩面='河南烩面', 虾仁滑蛋='虾仁炒蛋', 爆芡实='印度爆芡实', 香料酪乳='印度香料酪乳', 油浸小鲱鱼罐头='油浸小熏鱼', 高粱='高粱米', 杏皮饮='阿拉伯杏饮', 干青柠='黑柠檬', 槐花='洋槐花')
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'\(.*?\)', '', s.lower())).strip()
def sing(s):
    return ' '.join(x[:-3] + 'y' if x.endswith('ies') and len(x) > 4 else x[:-2] if re.search(r'(ch|sh|ss|x|to)es$', x) else x[:-1] if x.endswith('s') and not x.endswith(('ss', 'us', 'is')) and len(x) > 3 else x for x in s.split())
key = lambda s: sing(norm(s))

ALCO = r'(金酒|朗姆酒|葛缕子酒|烈酒|利口酒|开胃酒|马提尼|内格罗尼|鸡尾酒|酸酒|长岛冰茶|苦啤|波特啤酒|科隆啤酒|辣味啤酒|橙汁香槟|基尔酒|汽水红酒|贝利尼|白兰地|干邑|莫吉托|清酒|米酒|烧酒|啤酒|香槟|酒)$'
def place(sub, z):
    """drinks and sauces go to their own groups, whatever family their aroma belongs to"""
    if sub[:5] in ('ax95.', 'ax96.', 'ax97.', 'ax98.', 'ax99.') or sub.startswith('ax10') or z in ('姜撞奶', '炸鲜奶', '苏鲁古尼', '沙漠松露', '姜汁啤酒冻'): return sub
    if re.search(ALCO, z) and '姜汁啤酒' not in z: return 'ax100.s3'
    if re.search(r'(咖啡|拿铁)$', z): return 'ax100.s2'
    if re.search(r'茶$', z): return 'ax100.s1'
    if re.search(r'(沙拉酱|沙拉汁|肉汁|鲍汁|黑椒汁|酱汁|面汁|褐酱|绿酱|酸梅酱|辣酱|辣椒酱|酸辣酱|甜酸酱|椰子酱|芥末酱|蛋黄酱|奇米丘里酱|雷莫拉酱|蒜泥酱|薄荷酱|香菜酱|猪排酱|大阪烧酱|烤肉酱|披萨酱|鸡尾酒虾酱|棕酱|恩奇拉达红酱|阿尔弗雷多酱|伯那西酱|拌酱|包饭酱|核桃红椒酱|酸李子酱|辣椒膏|红椒膏)$', z): return 'ax101.s0'
    if re.search(r'(汽水|可乐|可乐饮|苏打汽水|奶昔|饮|莓果饮|煮水|煮果水|果干水|青柠水|鲜果水|杏皮水|柠檬水|柑橘水|苹果汁|橘子汁|桦树汁|冰饮|热饮|气泡饮|姜汁啤酒|紫萝卜汁|热奶|姜黄牛奶|木瓜牛奶|冬瓜露)$', z) or (re.search(r'汁$', z) and sub[:4] in ('ax44', 'ax45', 'ax46', 'ax47', 'ax48')): return 'ax100.s0'
    if re.search(r'(香料|香料碎|咖喱酱|黑盐|蒜盐|椒粉|芥末粉|汤粉|调味粉|调味精|辣椒碎|葵花油|大豆油|玉米油|米糠油|红花籽油|茶籽油|亚麻籽油|瓜籽油|瓜子油|紫苏籽油|花椒油|鹅油|牛板油|猪网油|酱油|酱油膏|豉油|香醋|黑醋|寿司醋|酒醋|雪莉醋|麦芽醋|高汤|出汁|素蚝油|肉汁粉|塔塔粉|香精|青芒果粉)$', z): return 'ax101.s1'
    return sub
ING = {}                                   # Chinese name of a dish -> names of its main ingredients
def read(name):
    ax, subs, foods, cur = [], [], [], None
    for l in open(os.path.join(F, name), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l: continue
        if l[0] == '#':
            i, zh, en, dz, de = l[1:].split('|'); ax.append({'id': i, 'domain': 'food', 'group': None, 'zh': zh, 'en': en, 'desc': {'zh': dz, 'en': de}, 'mech': None})
        elif l[0] == '@':
            p = l[1:].split('|'); cur = p[0].split()[0]
            if len(p) > 1: subs.append({'id': cur, 'axis': cur.split('.')[0], 'zh': p[1], 'en': p[2], 'desc': None})
        else:
            for x in ([l] if name.startswith('add_') else l.split(';')):
                m = re.match(r'^([^/]+)/([^:]+):([a-z,]+)(?:=(.+))?$', x.strip())
                if m and m[4]: ING[m[1]] = re.split('[,，]', m[4])
                if m: foods.append((place(cur, m[1]) if name.startswith('add_') else cur, m[1], m[2], [CODE[c] for c in m[3].split(',') if c in CODE]))
    return ax, subs, foods

def apply(ANC):
    """edit the base in place; returns {old item id: item id now, or None}"""
    I = ANC['items']; move = {}; also = collections.defaultdict(list)
    base = lambda z: re.sub(r'（.*?）|\(.*?\)', '', z).strip()
    for a in ANC['axes']:
        if a['id'] in NAMES: a['zh'], a['en'] = NAMES[a['id']]
    # new foods first, so that old entries can be folded into them
    a1, s1, f1 = read('dishes.txt'); a2, s2, f2 = read('singles.txt'); f2 += read('more.txt')[2]
    for p in sorted(glob.glob(os.path.join(F, 'add_*.txt'))):
        if os.path.basename(p)[4:-4] in open(os.path.join(F, 'ADDED')).read().split(): f2 += read(os.path.basename(p))[2]
    ANC['domains'].insert(0, {'id': 'food', 'zh': '日常食物', 'en': 'Everyday foods', 'desc': {'zh': '每天吃到喝到的菜肴、主食、点心、饮料和调味。每一种都连到它的味道、质地和香气。', 'en': 'The dishes, staples, sweets, drinks and sauces of every day, each linked to its tastes, textures and aromas.'}})
    ANC['axes'] += a1; ANC['subs'] += s1
    rp = os.path.join(F, 'registry.json'); REG = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else {}
    en = {}; zh = {}
    drop = [i for i in I if i.get('tag') != 2 and (i['sub'] in QUAL or i['zh'] in DROP)]
    dead = {i['id'] for i in drop} | {i['id'] for i in I if i.get('tag') != 2 and i['zh'] in TO and TO[i['zh']] != i['zh']}
    for i in I:
        if i['zh'] in REN and i.get('tag') != 2: i['zh'], i['en'] = REN[i['zh']]
    # one node for each food: the aroma family (where the food itself is filed) wins over the taste or texture example
    order = sorted((i for i in I if i['id'] not in dead), key=lambda i: (int(i['sub'][2:4]) < 44, i['id']))
    for i in order:
        ks = [('e', key(i['en'])), ('z', base(i['zh']))] if i.get('tag') != 2 else [('c' + str(i['id']), 1)]
        hit = next((zh[k] for k in ks[1:] if k in zh), None) if i.get('tag') != 2 else None
        if hit: move[i['id']] = hit['id']; also[hit['id']].append(i['sub'].split('.')[0]); dead.add(i['id']); continue
        for k in ks: (zh if k[0] == 'z' else en).setdefault(k, i)
    new = 0; more = {}; aka = {}
    for sub, z, e, al in f1 + f2:
        hit = zh.get(('z', FOLD.get(z, base(z)))) or en.get(('e', key(e)))
        if hit: also[hit['id']] += al; more[key(e)] = hit['id']; aka[base(z)] = hit['id']; continue
        k = key(e)
        if k not in REG: REG[k] = 'fd%04d' % (len(REG) + 1)
        o = {'id': REG[k], 'sub': sub, 'zh': z, 'en': e, 'tag': 0, 'added': 2}; I.append(o); new += 1; also[o['id']] += al
        zh.setdefault(('z', base(z)), o); en.setdefault(('e', k), o)
    json.dump(REG, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    lost = []
    for i in I:
        if i['id'] in dead and i['id'] not in move:
            t = TO.get(i['zh']); o = zh.get(('z', t)) if t else None
            if t and not o: lost.append((i['zh'], t))
            move[i['id']] = o['id'] if o else None
            if o: also[o['id']].append(i['sub'].split('.')[0])
    ANC['items'] = [i for i in I if i['id'] not in dead]
    for i in ANC['items']:
        own = i['sub'].split('.')[0]; al = [a for a in dict.fromkeys(also.get(i['id'], [])) if a != own]
        if al: i['also'] = al[:6]
        z = base(i['zh'])
        if i.get('tag') != 2 and (z in EAT or not (i['sub'] in SMELL or z in NOTEAT)): i['f'] = 1
    # relations between foods: what a dish is made of, and what a variety is a kind of
    I2 = {i['id']: i for i in ANC['items']}; bz = {}
    for i in ANC['items']:
        if i.get('tag') != 2: bz.setdefault(base(i['zh']), i['id'])
    for k, v in aka.items(): bz.setdefault(k, v)
    now = lambda x: I2.get(move.get(x, x) or '', {}).get('id')
    of = collections.defaultdict(list); lostI = collections.Counter()
    fm = os.path.join(F, 'made.tsv')
    for l in (open(fm, encoding='utf-8') if os.path.exists(fm) else []):
        a, b = l.rstrip('\n').split('\t'); a = now(a)
        if a: of[a] += [now(x) for x in b.split(',') if now(x)]
    for z, l in ING.items():
        a = bz.get(FOLD.get(z, base(z)))
        for x in l:
            j = bz.get(FOLD.get(x.strip(), base(x.strip()))) or (bz.get(TO.get(x.strip(), '')))
            if a and j: of[a].append(j)
            elif a: lostI[x.strip()] += 1
    fk = os.path.join(F, 'kind.tsv'); kind = {}
    for l in (open(fk, encoding='utf-8') if os.path.exists(fk) else []):
        a, b = map(now, l.rstrip('\n').split('\t')[:2])
        if a and b and a != b: kind[a] = b
    for a in list(kind):                    # no circles
        seen, b = {a}, kind[a]
        while b in kind and b not in seen: seen.add(b); b = kind[b]
        if b in seen: del kind[a]
    for i in ANC['items']:
        l = [x for x in dict.fromkeys(of.get(i['id'], [])) if x != i['id'] and x != kind.get(i['id'])][:5]
        if l: i['of'] = l
        if i['id'] in kind: i['kind'] = kind[i['id']]
    print('relations: dishes with ingredients', sum(1 for i in ANC['items'] if i.get('of')), 'kinds', len(kind), 'ingredient names not found', len(lostI), lostI.most_common(40))
    n = collections.Counter(i['sub'] for i in ANC['items'])
    for s in ANC['subs']: s['n'] = n.get(s['id'], 0)
    ids = {}
    for i in ANC['items']:
        if i.get('tag') != 2: ids.setdefault(key(i['en']), i['id'])
    for k, v in more.items(): ids.setdefault(k, v)
    al = {}
    for l in open(os.path.join(F, 'alias.txt'), encoding='utf-8'):
        for x in l.strip().split(';'):
            if '=' in x: a, b = x.split('='); al[key(a)] = '@' + b[3:] if b.startswith('zh:') else key(b)
    for i in ANC['items']:
        if i.get('tag') != 2: ids.setdefault('@' + base(i['zh']), i['id'])
    lostA = sorted({b for b in al.values() if b not in ids})
    for a, b in al.items():
        if b in ids: ids.setdefault(a, ids[b])
    print('alias targets missing', lostA)
    print('foods: new', new, 'folded or removed', len(dead), 'lost targets', lost, '| things now', len(ANC['items']), 'foods', sum(1 for i in ANC['items'] if i.get('f')), 'with sense links', sum(1 for i in ANC['items'] if i.get('also')))
    return move, ids

STATE = set('ripe raw fresh hot cold warm chilled iced cooked boiled steamed grilled roast roasted fried baked plain home-made homemade thick thin young mature tinned canned frozen unripe overcooked undercooked overripe underripe overboiled over-ripe leftover day-old dayold old large small whole good strong weak soft hard firm melted cut sliced chopped ground dry dried aged wild sweet spicy salty light heavy'.split())
def find(ids, en):
    """the base entry a card's food means: same name, a known other name, or the name without a word for its state"""
    k = key(en)
    if k in ids: return ids[k]
    w = k.split()
    while len(w) > 1 and (w[0] in STATE or w[0] in ('a', 'an', 'the', 'some', 'very')):
        w = w[1:]
        if ' '.join(w) in ids: return ids[' '.join(w)]
    return None
