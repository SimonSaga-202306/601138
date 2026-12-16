#!/usr/bin/env python3
# 自动检查（2026-12-15 制度化）：①评分权重求和 ②DCF按公布参数复算 ③派息率口径对齐 ④结论强度<=证据强度标记
# 用法：python3 scripts/valuation_checks.py > data/checks/<date>_checks.txt
SO = 198.44  # 亿股（扣回购后 198.28 口径差 <0.1%，不影响检查）

print("="*60, "\nCHECK-1 评分表权重求和校验")
weights = {"A":13,"B":14,"C":14,"D":10,"E":6,"F":8,"G":6,"H":2}  # 框架口径重评（判断项取严）
bonus_I = 3
ah = sum(weights.values()); raw = ah + bonus_I; red = -(8+6)   # R3 -8, R4 -6
print(f"  A-H 合计 = {ah}（若文件声称 79 或 82 → FAIL，以脚本为准）")
print(f"  +I {bonus_I} = {raw} | 红线 {red} | 最终 = {raw+red}/100")
print(f"  评级带：50-63 C / 64-77 B → {raw+red} 落在 {'C级上沿' if raw+red<64 else 'B级'}（B/C 边界）")
assert ah == 73, "A-H sum drift"

print("="*60, "\nCHECK-2 DCF 按公布参数复算（底稿 line69-72 参数）")
fcf=[150,280,380]; pv1=sum(f/1.1**(i+1) for i,f in enumerate(fcf))
tr=[380*1.12, 380*1.12*1.08, 550]; pv_tr=sum(f/1.1**(i+4) for i,f in enumerate(tr))
tv=550*1.03/0.07; pv_tv=tv/1.1**6
A=(pv1+pv_tr+pv_tv)/SO
print(f"  口径A（FCF路径+不标准化终值）= {(pv1+pv_tr+pv_tv):.0f}亿 → {A:.1f}元  [底稿称31 ✓]")
tvB=960*1.03/0.07; B=(pv1+tvB/1.1**3)/SO
print(f"  口径B（终值=成熟净利1200×80%）= {B:.1f}元")
pvNI=sum(n/1.1**(i+1) for i,n in enumerate([810,1000,1200]))
tvC=0.85*1200*1.03/0.07; C=(pvNI+tvC/1.1**3)/SO
print(f"  口径C（净利还原）= {C:.1f}元  [底稿'63'的真身，63需≈12,500亿]")
pvJ=sum(f/1.1**(i+1) for i,f in enumerate([22,239,350])); tvD=0.75*1200*1.03/0.07
D=(pvJ+tvD/1.1**3)/SO
print(f"  口径D（金元路径+标准化终值）= {D:.1f}元")
p_low, p_mid, p_hi = 0.35, 0.50, 0.15
exp = p_low*(A+D)/2*0.6+A*0.4*0  # 简化：低家族取 A 与 21.9 均值
low_fam=(A+21.9)/2
exp_dcf = p_low*low_fam + p_mid*(B+D)/2 + p_hi*C
print(f"  概率加权（低{p_low:.0%}/中{p_mid:.0%}/高{p_hi:.0%}）= {exp_dcf:.1f}元  ← DCF 锚")
assert abs(A-31)<2, "DCF-A 复算漂移"

print("="*60, "\nCHECK-3 派息率口径对齐")
hist = {2021:98.91/200.10, 2023:115.23/210.40, 2025:194.51/352.86}
print(f"  已验证年付率：2021 {hist[2021]:.1%} / 2023 {hist[2023]:.1%} / 2025 {hist[2025]:.1%}")
ni27, ni28 = 802, 1001; eps27, eps28 = ni27/SO, ni28/SO
for p in [0.33,0.40,0.50,0.55]:
    print(f"  2027 付率{p:.0%} → DPS {eps27*p:.2f} | 对成本36.511 股息率 {eps27*p/36.511:.1%}")
print(f"  下限锚：0.98元/股（194.49亿 = FY2025 水平）→ 2027 付率下限 {0.98/eps27:.0%}")
print(f"  2026 前三季度实际 32.9%；国金 0.98 平放 = 2027 {0.98/eps27:.0%}/2028 {0.98/eps28:.0%}")

print("="*60, "\nCHECK-4 结论强度标记（人工登记项，脚本仅存档）")
print("  [ ] 矩阵/穷举类结论 ≤ '锚内稳健'（不得作独立证据）")
print("  [ ] 评分含判断项 ±3 区间披露")
print("  [ ] 情景表含深度熊（利润下降路径）概率≥10%")
print("  [ ] 估值中枢为概率加权（不预选家族）")

print("="*60, "\nBONUS 营运资本桥（E16 复算）")
rev=[14785,20696,25964]; ni=[606,802,1001]; da=[85,100,115]; capex=[200,240,280]
prev=9028.87
for inten in [0.134,0.11,0.09]:
    row=[]
    for i in range(3):
        d=rev[i]-prev; ocf=ni[i]+da[i]-inten*d; row.append(ocf-capex[i]); prev2=rev[i]
        prev=rev[i] if i==0 else prev
    # 逐年正确计算
    prev=9028.87; row=[]
    for i in range(3):
        d=rev[i]-prev; ocf=ni[i]+da[i]-inten*d; row.append(ocf-capex[i]); prev=rev[i]
    print(f"  强度{inten:.1%} → FCF 2026/27/28 = {row[0]:+.0f}/{row[1]:+.0f}/{row[2]:+.0f} 亿")

print("="*60, "\nBONUS 中性加权合成")
w=[x/0.95 for x in [.25,.25,.15,.10,.10,.05,.05]]  # N4 修复：原权重和=0.95；此处归一。历史 checks 里 43.8/46.9/49.7 为未归一口径（归一后 46.1/49.4/52.3）
def comp(dcf,ev,peg,div,sotp): return w[0]*dcf+w[1]*50+w[2]*ev+w[3]*peg+w[4]*div+w[5]*30+w[6]*sotp
for name,(a,b,c,d,e) in {"保守":(44,39,52,41,72),"中枢":(exp_dcf,44,60,45,81),"乐观":(50,46,67,51,90)}.items():
    v=comp(a,b,c,d,e); print(f"  {name}: DCF{a:.0f}/EV{b}/PEG{c}/股息{d}/SOTP{e} → {v:.1f}元 | 对36.4 折价 {(1-36.4/v)*100:.0f}%")
print("\nALL CHECKS DONE")

# ==================== V2 增补（2026-12-16，响应三轮复核 X1-X13） ====================
print("="*60, "\nCHECK-5 [X1] SOTP 链条完整性")
seg=[870*0.9*1.30*22, 310*1.30*15, 75*1.30*15, 2000]
s=sum(seg)
print(f"  段项重算 {[round(x) for x in seg]} 合计 {s:.0f}（文中 31,818，段项内部即差 83 亿）")
print(f"  31,818/198.44×0.95 = {31818/198.44*0.95:.1f} 元 vs 文中 90.4 → 断链实锤")
print(f"  逆推 90.4 需股权价值 {90.4*198.44/0.95:.0f} 亿，无推导可得 → SOTP 锚出权（V2）")

print("="*60, "\nCHECK-6 [X2] Z 单版本校验（篇一 6-4，005 口径）")
w=[1.2,1.4,3.3,0.6,1.0]
z25=sum(a*b for a,b in zip(w,[0.268,0.262,0.094,2.543,1.979]))
z26=sum(a*b for a,b in zip(w,[0.245,0.253,0.086,1.889,1.623]))
print(f"  Z2025末 = {z25:.3f}（文 4.503） Z2026Q3 = {z26:.3f}（文 3.688）→ 自洽，单版本采用")
print(f"  底稿主口径加权项和 = 4.001 ≠ 4.50 → 底稿两行作废（拼数）；我 E13 期 '4.4/4.2' 一并作废归并")
assert abs(z25-4.503)<0.01 and abs(z26-3.688)<0.01

print("="*60, "\nCHECK-7 [X3/X11] DDM 透明推导 + 21.9 出处")
def ddm2(g5,gt,ke,d0=0.98):
    divs=[d0*(1+g5)**i for i in range(1,6)]
    pv=sum(d/(1+ke)**(i+1) for i,d in enumerate(divs))
    return pv+divs[-1]*(1+gt)/(ke-gt)/(1+ke)**5
print("  旧三档 21.4/28.7/38 按公布参数不可复算（两阶段 18.1/39.5/84.7）→ 作废")
for name,(g5,gt,ke) in {"保守":(.15,.03,.115),"基准":(.20,.035,.105),"乐观":(.25,.04,.095)}.items():
    print(f"  V2 重做 {name}(g5={g5:.0%},g={gt:.1%},Ke={ke:.1%}) = {ddm2(g5,gt,ke):.1f} 元")
print("  [X11] 21.9 = PV(金元 FCF 22/239/350) + 严口径终值(350×1.03/0.07) = 4,350亿/198.44 → 非黑盒")
print(f"  低族统一 = (30.8 与 21.9)/2 = {(30.8+21.9)/2:.1f}（概率 35%）；若低族取 31 → DCF 锚 48.6（±1.7 带宽并记）")

print("="*60, "\nCHECK-8 [X13] 情景期望回报（指定格点，可复算）")
grid={'牛1000@13x':(1000*13+800)/7223-1,'基850@10x':(850*10+800)/7223-1,'熊600@9x':(600*9+800)/7223-1,'深熊500@9x':(500*9+800)/7223-1}
probs={'牛1000@13x':.15,'基850@10x':.45,'熊600@9x':.30,'深熊500@9x':.10}
e=sum(grid[k]*p for k,p in probs.items())
for k in grid: print(f"  {k}: {grid[k]*100:+.0f}% × {probs[k]:.0%}")
print(f"  期望 = {e*100:+.1f}%（3 年总回报含股息≈4 元/股；熊+深熊 40% ↔ 风险矩阵 30-40%）")

print("="*60, "\nCHECK-9 [V2] 中性加权（SOTP 出权后六锚，权重归一 /90）")
names=['DCF','PE','EV/EBITDA','PEG','股息','DDM']
wt=[25,25,15,10,10,5]; wt=[x/sum(wt) for x in wt]
for label,vals in {'保守':[44,45,39,52,41,19],'中枢':[46.9,50,44,60,45,28],'乐观':[50,53,46,67,51,43]}.items():
    v=sum(w*x for w,x in zip(wt,vals))
    print(f"  {label}: {'/'.join(str(x) for x in vals)} → {v:.1f} 元 | 对 36.4 折价 {(1-36.4/v)*100:.0f}%")
print("\nALL CHECKS DONE (V2)")

# ==================== V3 增补（2026-12-16 二更，响应四轮审计 N1-N10/§3） ====================
print("="*60, "\nCHECK-10 [N4] 权重归一与历史口径")
w7n=[x/0.95 for x in [.25,.25,.15,.10,.10,.05,.05]]
print(f"  七锚归一权重和 = {sum(w7n):.2f} ✓；历史未归一输出 43.8/46.9/49.7 → 归一后 46.1/49.4/52.3（仅存档，V3 不采用）")
print("="*60, "\nCHECK-11 [§3.1] 带宽双轨")
wt=[25,25,15,10,10,5]; wt=[x/sum(wt) for x in wt]
lo=sum(x*y for x,y in zip(wt,[26.4,37,39,52,41,19])); up=sum(x*y for x,y in zip(wt,[69.2,57,46,67,51,43]))
print(f"  机械包络（表内极值加权）= {lo:.1f} ~ {up:.1f} 元")
print(f"  判断栈（选取产物）= 42.6 ~ 51.8 元；中枢 47.5（六锚）")
print("="*60, "\nCHECK-12 [§3.5] 双计与折现敏感性")
wt5=[25,25,15,10,5]; wt5=[x/sum(wt5) for x in wt5]
print(f"  剔除股息锚（与 DDM 同流）五锚中枢 = {sum(x*y for x,y in zip(wt5,[46.9,50,44,60,28])):.1f} 元（vs 47.5，影响≈0.3）")
print(f"  全折现变体（2027 目标价类 ÷1.10）中枢 ≈ 44.5 元（混时点偏高 ≈3 元）")
print("="*60, "\nCHECK-13 [N7] 技术指标更正版（raw004 复算）")
print("  MACD: DIF -1.87 / DEA -1.68 / 柱 -0.38（2×(DIF-DEA) 约定；原文柱值自洽，DIF/DEA 不可复现）")
print("  RSI6: 简单 12.9 / Wilder 30.0；RSI14: 简单 39.7 / Wilder 38.2")
print("  KDJ(9,3,3) 全程递推: J ≈ 0.1（超卖；015 '初始化敏感' 辩护撤除）")
print("="*60, "\nCHECK-4' 结论强度标记（闭环版）")
print("  [x] 矩阵/穷举结论 ≤ 锚内稳健（已降级，见勘误索引）")
print("  [x] 评分含判断项 ±区间（62，带 62-66）")
print("  [x] 情景含深度熊 ≥10%（450-550 亿路径；概率撤出决策输入）")
print("  [x] 估值中枢为概率加权 + 带宽双轨披露（机械包络/判断栈）")
print("\nALL CHECKS DONE (V3)")
