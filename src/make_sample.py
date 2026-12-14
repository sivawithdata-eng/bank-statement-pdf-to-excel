# Generates a DUMMY bank statement PDF (fake data) for demo purposes
import random, datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
random.seed(7)
rows=[["Date","Description","Debit","Credit","Balance"]]
bal=50000.00; d=datetime.date(2026,1,1)
descs_dr=["ATM WITHDRAWAL","UPI/SWIGGY","UPI/AMAZON","ELECTRICITY BILL","NEFT/RENT PAYMENT","POS/PETROL BUNK","UPI/GROCERY STORE"]
descs_cr=["SALARY CREDIT","NEFT/CLIENT PAYMENT","INTEREST CREDIT","UPI/REFUND"]
for i in range(45):
    d+=datetime.timedelta(days=random.randint(0,2))
    if random.random()<0.25:
        amt=round(random.uniform(1000,40000),2); bal+=amt
        rows.append([d.strftime("%d-%m-%Y"),random.choice(descs_cr),"",f"{amt:,.2f}",f"{bal:,.2f}"])
    else:
        amt=round(random.uniform(100,8000),2); bal-=amt
        rows.append([d.strftime("%d-%m-%Y"),random.choice(descs_dr),f"{amt:,.2f}","",f"{bal:,.2f}"])
ss=getSampleStyleSheet()
doc=SimpleDocTemplate("sample_input/sample_statement.pdf",pagesize=A4)
t=Table(rows,repeatRows=1,colWidths=[70,200,70,70,80])
t.setStyle(TableStyle([("GRID",(0,0),(-1,-1),0.4,colors.grey),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1f4e79")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTSIZE",(0,0),(-1,-1),8),("ALIGN",(2,1),(-1,-1),"RIGHT")]))
doc.build([Paragraph("DEMO BANK LTD - Account Statement (SAMPLE / FAKE DATA)",ss["Title"]),Paragraph("Account: XXXXXX1234 | Period: Jan-Mar 2026 | Opening Balance: 50,000.00",ss["Normal"]),Spacer(1,10),t])
