"""Files every food by what it is made of in biology: kingdom, then group (cereals, legumes, mammals, molluscs ...).
A dish goes where its first main ingredient goes. Writes `bio` on each food and the list of groups to anchors.json."""
import json, os, re, collections
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site', 'data', 'anchors.json')
TREE = [('plant', 'gr le ro lf fv fl fr nu hb bv su'), ('fungi', 'fu ye'), ('algae', 'al'), ('animal', 'ma po eg mi he fi cr mo in'), ('mineral', 'wa sa'), ('made', 'sy')]
SUB = {}  # default of a subfamily
def d(c, s):
    for x in s.split(): SUB[x] = c
d('su', 'ax00.s0 ax01.s2 ax35.s0 ax59.s0 ax59.s1 ax59.s3 ax99.s2'); d('hb', 'ax02.s1 ax51.s0 ax51.s1 ax51.s2 ax51.s3 ax51.s4 ax55.s0 ax55.s1 ax55.s2 ax55.s3 ax55.s4 ax56.s0 ax56.s1 ax56.s2 ax56.s3 ax56.s4 ax101.s0')
d('sa', 'ax03.s0 ax09.s0 ax64.s3 ax101.s1'); d('sy', 'ax04.s0 ax10.s0 ax15.s0 ax21.s0 ax40.s0 ax41.s0'); d('fi', 'ax04.s1 ax64.s1 ax97.s1'); d('wa', 'ax16.s0 ax17.s1 ax18.s1 ax32.s0 ax08.s0 ax100.s0')
d('gr', 'ax07.s0 ax28.s0 ax29.s0 ax30.s0 ax31.s0 ax58.s0 ax58.s1 ax58.s3 ax58.s4 ax61.s1 ax61.s2 ax61.s3 ax61.s8 ax95.s0 ax95.s1 ax95.s2 ax95.s3 ax95.s4 ax98.s0 ax98.s1 ax98.s2 ax99.s0')
d('fr', 'ax06.s0 ax20.s0 ax22.s0 ax44.s0 ax44.s1 ax44.s2 ax44.s3 ax44.s4 ax45.s0 ax45.s1 ax45.s2 ax45.s3 ax45.s4 ax46.s0 ax46.s1 ax46.s2 ax46.s3 ax46.s4 ax47.s0 ax47.s1 ax47.s2 ax48.s0 ax48.s1 ax48.s2 ax48.s3 ax61.s0 ax61.s4 ax100.s3')
d('ma', 'ax19.s1 ax34.s0 ax39.s0 ax62.s0 ax62.s2 ax62.s3 ax63.s1 ax96.s2 ax97.s0'); d('mi', 'ax05.s0 ax19.s2 ax24.s0 ax26.s0 ax60.s0 ax60.s1 ax60.s2 ax60.s3 ax99.s1'); d('eg', 'ax37.s0 ax38.s0 ax97.s2')
d('po', 'ax27.s0 ax62.s1'); d('ro', 'ax23.s0 ax33.s0 ax52.s0 ax52.s2 ax53.s2 ax36.s0'); d('fl', 'ax49.s0 ax49.s1 ax49.s2 ax49.s3 ax49.s4 ax49.s5'); d('lf', 'ax50.s1 ax50.s4 ax52.s1 ax52.s4 ax52.s5 ax96.s0 ax96.s1 ax97.s3'); d('fv', 'ax50.s2 ax52.s3')
d('fu', 'ax53.s0'); d('nu', 'ax57.s0 ax57.s2 ax57.s3'); d('le', 'ax57.s1 ax60.s4 ax61.s5 ax96.s3'); d('bv', 'ax58.s2 ax61.s6 ax100.s1 ax100.s2'); d('in', 'ax59.s2'); d('al', 'ax64.s0'); d('cr', 'ax64.s2'); d('sa', 'ax25.s0')
ONE = {}
def o(c, s):
    for x in re.split('[、\\s]+', s.strip()): ONE[x] = c
o('su', '冰糖 粗糖 方糖 甘蔗 甘蔗汁 椰糖 白砂糖 糖粉 红糖 黑糖 蔗糖 跳跳糖 QQ糖 止咳糖浆 口香糖 泡泡糖 能量饮料 碳酸饮料 汽水 苏打汽水 可乐 无糖可乐')
o('gr', '酱油盐 面包心 凉面 啤酒泡沫 布丁 年糕 麻薯 贝果 糍粑 糯米纸 香蕉面包 玉米须 玉米叶 玉米 煮玉米 罐头玉米 糯玉米 秘鲁大粒玉米 米饼 早餐谷物片 藏式糌粑 米糊 白酒 米酒 烧酒 威士忌 伏特加 金酒 米浆 燕麦奶 未化开的淀粉 小麦蛋白 飞机餐 食堂饭 塔可壳 披萨 炸物 小点心 凉糕 自酿酒 格瓦斯 啤酒 酒糟 酸面团 发面 发酵面糊 醪液 醪糟 椰棕汁_ 植物鲜奶油_ 荞麦 醋_ 薄荷面_')
o('le', '酱油 豆腐 豆皮 臭豆 臭豆腐 苜蓿芽 黑豆芽 花生芽_ 豆芽 绿豆汤 豌豆汤 豌豆 罐头豌豆 蚕豆 四季豆 毛豆 豇豆 芸豆 黑豆 白豆 蚕豆干 甜脆豌豆 细四季豆 黄四季豆 扁四季豆 油豆角 红花菜豆 峨眉豆 四棱豆 豌豆荚 荷兰豆 青豆荚 豌豆苗 煮豆 酸豆角炒肉 罗望子 角豆 绿豆淀粉 炖豆子 皂角米 高蛋白粉 蛋白粉 水解蛋白 葛根 葛根粉 凉薯 普通食用油 零陵香豆 豆浆 甘草_')
o('ro', '山药泥 魔芋 魔芋丝 木薯淀粉 红薯淀粉 土豆淀粉 西米 辣根 山葵 辣根酱 生姜 干姜 子姜 姜糖 高良姜 姜黄 鲜姜黄 山柰 凹唇姜 野蒜 甜菜糖浆_ 马蹄粉 虎坚果 菱角_ 黑糖珍珠 萝卜 樱桃萝卜 芜菁 大头菜 青头菜 青萝卜 心里美萝卜 韩国小萝卜 芜菁甘蓝 青菜头 蒜油 果蔬脆片 香菜根 人参 当归 黄芪 蒲公英根')
o('lf', '芝麻叶 蒜苗 韭菜 细香葱 大葱 韭黄 蒜薹 蒜黄 沙葱 韭葱 大黄 竹笋 冬笋 春笋 藕带 芋梗 芦荟 仙草 口罩_ 紫苏叶 青草汁 嫩芽 桃胶 红花_ 龟苓膏_ 木薯叶炖菜 焯青菜 清汤 罐头汤 蔬果汁 花生芽 橡胶_ 茼蒿 椰棕汁 桦树汁 棕榈芯 冷汤 热汤 丝绒浓汤')
o('fl', '西兰花 花椰菜 西兰苔 罗马花椰菜 紫芽西兰花 松花菜 朝鲜蓟 黄花菜 角瓜花 香蕉花 韭菜花 茉莉花茶 桂花蜜 丁香 藏红花 番红花 啤酒花 洋甘菊 酸豆 黑醋栗芽_ 蘘荷 藿香_ 柳兰茶 款冬 花粉 蜂花粉')
o('fr', '橙子 橄榄 黑橄榄 腌橄榄 卡拉马塔橄榄 酸豆果 橄榄油 烟熏橄榄油 葡萄籽_ 葡萄籽油_ 红酒单宁 奇异果 柚子胡椒 果冻 果汁 水果茶 水果沙拉 果泥 冰沙饮 石榴糖蜜 贵腐 盐肤木 白兰地 朗姆酒_ 棕榈油 塔塔粉 可乐_ 利口酒 挥发酸 醋 桑葚 槟榔 干玫瑰果')
o('fv', '煮蔬菜_ 秋葵 炸蔬菜饼 番茄 辣木荚')
o('nu', '坚果 熟栗子 烟熏杏仁 杏仁香精 核桃皮 核桃青皮 芥末 芥末籽 芥子油 莲子 芡实 菱角 橡子冻 红花籽油 茶籽油 紫苏籽油 蚂蚱_ 葡萄籽 葡萄籽油 木瓜籽 菠萝蜜籽 芝麻 藜麦 奇亚籽 腰果奶 杏仁奶 植脂末 植物鲜奶油 白果 炸油 胭脂树籽_ 椰子片')
ONE['藜麦'] = 'gr'; ONE['椰子片'] = 'fr'; ONE['苋菜籽'] = 'gr'
o('hb', '苦药 喉糖 薄荷糖 胭脂树籽 柠檬香茅糖 青柠叶 咖喱叶 甘草糖 草药茶 蘸料 腌料 龙舌兰_ 椒盐 土耳其辣椒碎 泡椒凤爪_ 苦精 奎宁水')
o('bv', '热茶 可可脂起霜 巧克力 柠檬茶 柚子茶 果茶_ 浆果茶 马黛茶')
o('fu', '松露 沙漠松露 蘑菇汤 松露油'); o('ye', '酵母提取物 酵母 鲜酵母 酵母浸膏 味精_'); o('al', '地皮菜 发菜 琼脂 海葡萄 昆布 紫菜 海带')
o('ma', '脆骨 骨头 骨汤 高汤 肉汁 速溶肉汁粉 猪网油 牛板油 泥煤烟_ 火锅 火锅底料_ 砂锅炖菜 氧化脂肪 猪蹄 牛舌 毛肚 猪耳朵 兔肉 小牛肉 牛筋 驼肉 猪大肠 野猪肉 野兔 辣条_')
o('po', '炸鸡皮 鸡心 鸡胗 燕窝 鸡爪 泡椒凤爪 火鸡 鹅肉 鸡软骨 野鸡 鹅油 鸭血 鸭胗 鸭肠 鸭舌 鸭掌 鸭头 鸭肝 鸡脖 鸡肠 鸡尾肉 鸡杂')
o('eg', '蛋 煮鸡蛋 煎蛋 蛋黄 咸蛋 皮蛋 鸭蛋 鹅蛋 鸽子蛋 土鸡蛋 烤鸡蛋 舒芙蕾 蛋白霜 蛋黄酱 柠檬凝乳 慕斯')
o('mi', '爆浆芝士 烤布蕾 奶油硬糖 太妃糖 牛轧糖 奶皮子 凯玛克'); o('fi', '熏鱼 熏鳗鱼 熏鲭鱼 熏鳟鱼 熏小鲱鱼 鲣节 鱼露')
o('mo', '贝类 生蚝 蚝油 蛤蜊 扇贝 青口 鱿鱼 烤鱿鱼 章鱼 鱿鱼干 干贝 蜗牛 血蚶 蚬子 带子 北极贝 海螺 花螺 小章鱼 小鱿鱼 墨鱼 鲍鱼 田螺 海鲜汤_')
o('oi', '海胆 海参 海蜇'); o('in', '蜂蜡 蜂蜜水 蜂王浆 蜂巢 蜜汁'); o('wa', '冰 水 刨冰 冷藏饮料 温酒_'); o('sa', '小苏打 碱水 钙片 印度黑盐 盐')
o('sy', '味精 代糖 赤藓糖醇 木糖醇 甜菊糖 烟熏液 爆珠 速溶粉 罐头_ 膨化零食_ 高浓度乙醇 中浓度乙醇 泥煤烟')
o('hb', '甜菊糖'); o('gr', '膨化零食 果脯_ 温酒'); o('fr', '罐头 葡萄酒 鸡尾酒 果脯'); o('su', '朗姆酒 枫糖 焦糖 糖蜜'); o('lf', '龙舌兰 梅斯卡尔 泥煤_ 龟苓膏_'); o('hb', '龟苓膏'); o('cr', '虾 蟹 小龙虾')
o('cr', '虾皮'); o('nu', '黑瓜子 瓜子'); o('fl', '樱花茶'); o('fr', '棕榈果汤 气泡酒饮 冰沙 柑橘冰沙'); o('su', '酸味软糖 香料朗姆 瓜拉纳汽水 蜜瓜汽水'); o('gr', '千层面 老婆饼 德式香料姜饼')
o('lf', '蔬菜汤 关东煮_'); o('bv', '三合一咖啡 松露巧克力'); o('ma', '猎人炖肉 山羊咖喱'); o('mi', '薄荷巧克力冰淇淋 咖啡冰淇淋'); o('eg', '卤蛋'); o('ro', '凉拌折耳根')
o('po', '烟熏鸭 鸡肝 鸭血粉丝汤')
o('hb', '埃塞辣椒香料 是拉差 辣酱 蒜蓉辣酱 也门青辣酱 格鲁吉亚辣酱 黑椒汁')
# second pass: every food read once by group (Dec 2026)
o('le', '辣味花生 粉丝 凉粉 泰式凉拌粉丝 蚂蚁上树 炸油'); o('fl', '菊花茶 椴树花茶 洋甘菊茶'); o('ro', '生姜茶 奶酪土豆泥 菊苣咖啡 蕨饼 韩式杂菜 土豆粉')
o('su', '奶油苏打汽水 根汁汽水 龙须糖 烟熏枫糖 橙味软糖 棉花软糖 烤棉花糖 软糖 小熊软糖 果冻糖 太妃糖 奶油硬糖 牛轧糖 牛奶糖 奶糖 软糖方 土耳其软糖 彩色软心豆糖 草莓糖 葡萄味糖 红色水果糖 香蕉糖 苹果味糖 樱桃糖 梅子糖 话梅糖')
o('nu', '菜籽油 葵花籽油 坚果棒 冰粉 槟榔'); o('eg', '沙拉酱 培根煎蛋'); o('po', '鹅肝'); o('ma', '日式猪肉味噌汤 冒菜 炸串 番茄牛腩 大肠包小肠 马萨曼咖喱'); o('mo', '花甲粉丝'); o('mi', '布丁 芝士蛋糕')
o('gr', '煎饼果子 棉花糖巧克力夹心饼 蟹粉小笼包 汉堡 牛肉汉堡 芝士汉堡 热狗 玉米热狗 辣肉酱热狗 炸鸡汉堡 鱼肉汉堡 羊肉饭 约旦酸奶羊肉饭 华夫饼配奶油 酸奶蛋糕 牛奶面条汤 大阪烧 泡菜饼 布朗尼 黑森林蛋糕 熔岩巧克力蛋糕 咖啡核桃蛋糕 坚果蛋糕 歌剧院蛋糕 费南雪 香草月牙饼干 杏仁饼干 意式杏仁小饼 核桃酥 黄姜饭 胡萝卜蛋糕 香蕉蛋糕 菠萝翻转蛋糕 果子蛋糕 苹果松糕 蓝莓松饼 鸟奶蛋糕 天使蛋糕 手指饼干 舒芙蕾松饼 蛋挞 蛋卷 蛋黄酥 鸡蛋仔 藏红花饭 玫瑰鲜花饼 桂花糕 夏卷 白醋 陈醋 香醋')
o('hb', '花椒油 帕能咖喱酱 布法罗辣酱 七味粉 扎塔尔 烧烤撒料 芥末 黄芥末 第戎芥末 芥末籽 芥子油 芥末粉 日式黄芥末 颗粒芥末酱 蜂蜜芥末酱 巴伐利亚甜芥末 青酱 黄咖喱酱 塔可调味粉 卡真香料 泰式辣椒膏 霹雳霹雳辣酱 桑巴酱 剁椒 奇米丘里酱 韩式辣酱 咖喱块 草本利口酒 查特酒 茴香酒 茴香烈酒 辣椒醋酱 甜辣酱 哈瓦那辣椒酱 薄荷酱 柠檬胡椒粉 恰特玛莎拉 印度薄荷香菜酱 盐肤木')
o('fv', '希腊沙拉 墨西哥酿辣椒 腌墨西哥辣椒 虎皮青椒 意式腌青椒'); o('fr', '柚子茶 浆果茶 未熟水果 柠檬派'); o('sa', '蒜盐 酱油盐'); o('lf', '脱水蔬菜 蔬菜清汤 蒌叶包')
# foods of the gap round (Dec 2026)
o('in', '莫帕内虫干 安哥拉蒜炒毛虫 墨西哥蚁卵 炸蟋蟀 炸竹虫 蚕蛹 老挝蚂蚁卵酸汤'); o('po', '鸵鸟肉 鸵鸟肉炖菜'); o('oi', '海鞘 雅加达红酱海蜇鱿鱼沙拉_'); o('he', '蛙肉 鳄鱼肉 烩牛蛙')
o('lf', '墨西哥碱蓬炖莫莱'); o('ma', '藏式咖喱炖羊头'); o('le', '日式蜜豆红豆沙 蜜树茶_'); o('ro', '埃塞假蕉发酵饼'); o('mi', '麻薯冰淇淋'); o('fl', '蜜树茶'); o('mo', '蒙特塞拉特海螺_')
# seasonings and starters that dishes often list first do not decide what a dish is
WEAK = {'sa', 'wa', 'sy', 'su', 'hb', 'ye'}
LOW = {'面粉'}
def main():
    A = json.load(open(P, encoding='utf-8')); N = {i['id']: i for i in A['items']}; memo = {}
    def cl(i, depth=0):
        if i in memo: return memo[i]
        x = N[i]; z = x['zh'].replace(' ', '')
        if z in ONE: r = ONE[z]
        else:
            memo[i] = None; r = None; of = [j for j in x.get('of', []) if j in N and j != i]; cs = [c for c in (cl(j, depth + 1) for j in of) if c]
            strong = [c for c in cs if c not in WEAK]
            own = SUB.get(x['sub'])
            if own in ('ma', 'fi', 'po', 'eg', 'cr') and x['sub'][:4] == 'ax97' and strong:
                r = strong[0]
            elif strong: r = strong[0]
            elif x.get('kind') in N and cl(x['kind'], depth + 1): r = cl(x['kind'], depth + 1)
            elif cs: r = cs[0]
            else: r = own
        memo[i] = r; return r
    cnt = collections.Counter(); un = []
    for x in A['items']:
        x.pop('bio', None)
        if x.get('f'):
            c = cl(x['id'])
            if not c: un.append(x['zh']); continue
            x['bio'] = c; cnt[c] += 1
    A['bio'] = [[k, [c for c in g.split() if cnt[c]] ] for k, g in TREE]
    for k, g in A['bio']:
        if k == 'animal' and cnt['oi']: g.insert(-1, 'oi')
    json.dump(A, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('biology:', dict(cnt), 'without', un[:20])
if __name__ == '__main__': main()
