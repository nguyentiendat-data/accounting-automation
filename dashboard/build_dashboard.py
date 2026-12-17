"""Offline interactive dashboard and static PNG generated from actual pipeline outputs."""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]

def build():
    out=ROOT/'data/processed'; target=ROOT/'dashboard'
    m=pd.read_csv(out/'monthly_finance.csv'); b=pd.read_csv(out/'bank_reconciliation.csv'); d=pd.read_csv(out/'document_reconciliation.csv'); summary=json.loads((out/'summary.json').read_text())
    months=m.to_dict('records'); payload=json.dumps({'months':months,'summary':summary},ensure_ascii=False)
    template=(target/'template.html').read_text(encoding='utf-8');(target/'index.html').write_text(template.replace('/*DATA*/',payload),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    fig=plt.figure(figsize=(13,8),facecolor='#eef3f8');g=fig.add_gridspec(3,2,height_ratios=[.68,2.1,1.7],hspace=.72,wspace=.26,top=.83,bottom=.09,left=.14,right=.95)
    fig.text(.075,.945,'ACCOUNTING CONTROL  /  FINANCE ANALYTICS',fontsize=20,fontweight='bold',color='#17314d');fig.text(.076,.904,'Synthetic e-commerce sandbox   |   Jan–Nov 2026   |   Full-period results',fontsize=11,color='#526a80')
    top=fig.add_subplot(g[0,:]);top.axis('off')
    for i,(label,val) in enumerate([('Revenue',f"{summary['revenue_vnd']/1e9:.2f} bn"),('Operating result*',f"{summary['operating_result_vnd']/1e9:.2f} bn"),('Net cash flow',f"{summary['net_cash_vnd']/1e9:.2f} bn"),('Bank match rate',f"{summary['bank_match_rate']:.2%}")]):
        x=i*.25;top.text(x+.012,.83,label,fontsize=11,color='#526a80',transform=top.transAxes);top.text(x+.012,.15,val,fontsize=21,fontweight='bold',color='#17314d',transform=top.transAxes)
    ax=fig.add_subplot(g[1,0]); x=range(len(m));ax.bar([v-.19 for v in x],m.revenue_vnd/1e9,.38,label='Revenue',color='#167c80');ax.bar([v+.19 for v in x],m.expense_vnd/1e9,.38,label='Expenses',color='#9bb4cb');ax.set_xticks(list(x),[v[5:] for v in m.month]);ax.set_title('Accrual revenue and expenses',loc='left',fontweight='bold');ax.set_ylabel('VND billion');ax.legend(frameon=False,ncol=2,fontsize=9)
    ax=fig.add_subplot(g[1,1]);ax.plot(list(x),m.net_cash_vnd/1e9,color='#167c80',marker='o',linewidth=2);ax.axhline(0,color='#aab8c6',linewidth=.8);ax.set_xticks(list(x),[v[5:] for v in m.month]);ax.set_title('Net cash flow by month',loc='left',fontweight='bold');ax.set_ylabel('VND billion')
    ax=fig.add_subplot(g[2,0]);statuses=['matched','bank_only','amount_mismatch','ledger_only'];vals=[summary['bank_status'].get(s,0) for s in statuses];ax.barh(range(4),vals,color=['#167c80','#d49b43','#cc655d','#8299b0']);ax.set_yticks(range(4),['Matched','Bank only','Amount mismatch','Ledger only']);ax.invert_yaxis();ax.set_xlim(0,max(vals)*1.2);ax.bar_label(ax.containers[0],padding=4,fmt='%d',fontsize=9);ax.set_title('Bank vs ERP exceptions',loc='left',fontweight='bold')
    ax=fig.add_subplot(g[2,1]);st=['paid','partial','unpaid','overpaid'];v=[summary['document_status'].get(s,0) for s in st];ax.barh(range(4),v,color=['#167c80','#d49b43','#cc655d','#8299b0']);ax.set_yticks(range(4),[s.title() for s in st]);ax.invert_yaxis();ax.set_xlim(0,max(v)*1.2);ax.bar_label(ax.containers[0],padding=4,fmt='%d',fontsize=9);ax.set_title('Document settlement status',loc='left',fontweight='bold')
    for ax in fig.axes[1:]:
        ax.set_facecolor('white');ax.spines[['top','right','left']].set_visible(False);ax.spines['bottom'].set_color('#d9e3eb');ax.tick_params(length=0,labelsize=9);ax.grid(axis='y',alpha=.12);ax.set_axisbelow(True)
    fig.text(.076,.027,'*Simplified operating result = invoice revenue minus modeled expenses; not audited net income. All data is fictional.',fontsize=9,color='#526a80');fig.savefig(ROOT/'docs/dashboard_preview.png',dpi=150,facecolor=fig.get_facecolor());plt.close(fig)
if __name__=='__main__': build()
