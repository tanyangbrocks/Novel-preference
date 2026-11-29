import os,re,sys,zipfile,io
sys.stdout.reconfigure(encoding='utf-8')
S=set("这个们来为与会对时说样发过点还现开关门问题习书车长间东动实经应见觉视读认识论请谁让记设计该语误调谈谢负贵货买卖费资质钱银阅终结给统绝编约级组细织练总绿网继续纪录览创简页显顺须预领频风飞马鸟龙价优备传仅华单厂历压县参双变气术机体写爱态断热环产严业丛两临举义乐乡乱争亏云亚亲亿众伤伦伟伪侠侣侥侦侧侨俭债倾偿储儿兑党兰兴养兽册军农冯决况冻净凉减凑凤处复够头夺奋奖妇妈姜娱婴学宁宝宠审宪宫宽宾寻导寿将尔尘尝层属岁岛岭币师帐帮带帅库庆废异弃张弹强归当彦彻征径忆忧怀恋恶恼悬惊惨惯愤愿户扑执扩扫扬扰抚抢护报拟择拥拦拨挂挑挡挣捡换损摄摆摇撑数无旧旷显晋晓晕暂朴杀杂权条杨极构枪柜标栋树桥梦检楼欢欧毁毕毙汇汉污汤沟没浅测济浏浑浓涂涌涛润涨渐渔温湾湿满滚滞滤滥灭灯灵灾炉炼烂烦烧烫爷牵犹狈狮独狭猎献玛现瑶电画畅畴疗疮疯痒痴皱盏监盖盘矫矿码砖础硕确碍礼祸离秃秆种积称稳穷窃窍竞笔笼筑筛签类粮紧纠红纫纯纲纳纵纷纸纹纺纽线绍绕绘络绩绪维绵综缓缘缚缠缩缴罗罚罢羁翘耸聂职联聪肃肠肤胆胜脉脏脑腊腻艰艺节芦苍苏范茎荐荒药莱获莲菜萝蒙蓝蔑虏虑虚虫蚀蚁蛮补装裤规觉解触誉订讥讨训议讯讲许讼访证评诉词译试诗诚话诞诱诸诺课谅谊谋谎谐谓谚谜谣谦谨谬豫贝贞贡财责贤败账贩贪贫购贯贱贴贷贸贺贼贾赋赌赏赔赖赚赛赞赠赢赵趋跃踊轨轩转轮软轰轴轻载较辅辆辈辉输辑辖辞边达迁迈运远违连迟适选逊递邓邮郑邻酝酱释针钉钓钟钢钥钦铁铃铅铜链销锁锅锋错锡锤锦键锯镇镜闪闭闯闲闷闹闻阀阁队阳阴阵阶际陆陈险随隐隶难雏雕雾霁静韩顶项顾颁颂颅颇颈颗颜额飘饥饭饮饰饱饼馆驱驳驴驶驻驼骂骄验骑骗骚骤髓鬓鱼鲁鲜鸡鸣鸭鸿鹅鹤鹰麦黄齐齿龄龟")
S-=set("面首角解挑征污豫痴云荒")
def texts():
    for root,dirs,files in os.walk('.'):
        dirs[:]=[d for d in dirs if d not in ('.git','data_raw','data_processed','.quarto','__pycache__') and not d.endswith('_files')]
        for f in files:
            if f=='check_simplified.py': continue
            p=os.path.join(root,f); e=f.lower().rsplit('.',1)[-1]
            try:
                if e in('md','qmd','csv','yml','yaml','py','ps1','txt','json'):
                    yield p,open(p,encoding='utf-8-sig',errors='ignore').read()
                elif e in('docx','pptx'):
                    z=zipfile.ZipFile(p); t=''
                    for n in z.namelist():
                        if n.endswith('.xml') and ('document' in n or 'slides/slide' in n or 'sharedStrings' in n): t+=z.read(n).decode('utf-8','ignore')
                    yield p,re.sub(r'<[^>]+>',' ',t)
            except Exception as ex: pass
tot=0
for p,t in texts():
    hits={}
    for m in re.finditer('['+''.join(S)+']',t): hits.setdefault(m.group(),[]).append(m.start())
    if hits:
        tot+=sum(len(v) for v in hits.values())
        print(p, {k:len(v) for k,v in hits.items()})
        c=next(iter(hits.items())); i=c[1][0]; print('   ',repr(t[max(0,i-20):i+25]))
print('總計',tot)

# 渲染輸出（html/docx/pdf）
import glob
try:
    import fitz
except Exception:
    fitz=None
for p in glob.glob('report/_output/**/*',recursive=True):
    e=p.lower().rsplit('.',1)[-1]
    t=''
    if e=='html': t=open(p,encoding='utf-8',errors='ignore').read()
    elif e=='docx':
        z=zipfile.ZipFile(p); t=z.read('word/document.xml').decode('utf-8','ignore')
    elif e=='pdf':
        try:
            from pypdf import PdfReader
            t=''.join(pg.extract_text() or '' for pg in PdfReader(p).pages)
        except Exception as ex: print('略過',p,ex)
    h=set(re.findall('['+''.join(S)+']',t))
    if h: print('輸出含簡體',p,h)
print('輸出掃描完成')
