from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

def make_pdf(x):
    buf=BytesIO(); styles=getSampleStyleSheet(); styles['Title'].textColor=colors.HexColor('#403b96'); styles['Heading2'].textColor=colors.HexColor('#403b96')
    def p(v,style='BodyText'): return Paragraph(escape(str(v)).replace('\n','<br/>'),styles[style])
    story=[p('ResumeIQ | Career intelligence','Title'),p('Resume analysis report','Heading2'),p(x.get('filename','Resume')),p(x.get('created','')),Spacer(1,16),p(str(x.get('score',0))+'%  ATS-style estimate','Title'),p('Heuristic estimate, not an official ATS score.')]
    b=x.get('breakdown',{}); rows=[[p('Metric'),p('Score')]]+[[p(k.replace('_',' ').title()),p(str(v)+'%')] for k,v in b.items()]; table=Table(rows,colWidths=[320,120]);table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5e7fa')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f2f5fa')]),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]));story.extend([Spacer(1,12),table]);
    if len(x.get('matched',[]))+len(x.get('missing',[]))<8: story.append(p('Limited job description: interpret this score with caution.'))
    for title,key in [('Matched keywords','matched'),('Missing keywords','missing'),('Resume sections','sections'),('Recommendations','suggestions'),('AI coaching status','ai_status'),('AI coaching','ai_feedback')]:
        v=x.get(key);story.append(p(title,'Heading2'))
        if isinstance(v,dict): v=[f'{k}: {"Found" if a else "Not detected"}' for k,a in v.items()]
        if isinstance(v,list):
            for a in v: story.append(p(a))
            if not v: story.append(p('None'))
        else:
            for line in str(v or 'Not available').splitlines(): story.append(p(line))
    def footer(c,d): c.setFont('Helvetica',9);c.setFillColor(colors.HexColor('#64748b'));c.drawString(42,25,'ResumeIQ | Private career report');c.drawRightString(550,25,str(d.page))
    SimpleDocTemplate(buf,pagesize=A4,leftMargin=42,rightMargin=42,topMargin=40,bottomMargin=42).build(story,onFirstPage=footer,onLaterPages=footer);buf.seek(0);return buf
