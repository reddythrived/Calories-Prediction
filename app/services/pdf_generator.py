import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

class PDFGenerator:
    """
    Generates professional hospital-style PDF health reports combining:
    - User health vitals
    - Food intake & exercise analytics
    - Recommendations
    - Embedded dynamic visualization charts
    """
    @staticmethod
    def generate_report(user, health_stats, food_history, exercise_history, recommendations, file_path):
        # Setup document
        doc = SimpleDocTemplate(
            file_path,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        
        styles = getSampleStyleSheet()
        
        # Custom Styles
        primary_color = colors.HexColor("#1A365D")   # Sleek Dark Blue
        secondary_color = colors.HexColor("#319795") # Teal Accent
        dark_neutral = colors.HexColor("#2D3748")    # Charcoal body text
        light_neutral = colors.HexColor("#EDF2F7")   # Light gray table background
        
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontSize=22,
            leading=26,
            textColor=primary_color,
            spaceAfter=15,
            alignment=0 # Left
        )
        
        section_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            leading=18,
            textColor=primary_color,
            spaceBefore=15,
            spaceAfter=8,
            keepWithNext=True
        )
        
        body_style = ParagraphStyle(
            'ReportBody',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            textColor=dark_neutral
        )
        
        bullet_style = ParagraphStyle(
            'ReportBullet',
            parent=styles['Normal'],
            fontSize=9.5,
            leading=13,
            textColor=dark_neutral,
            leftIndent=15,
            firstLineIndent=-10,
            spaceAfter=4
        )
        
        bold_body_style = ParagraphStyle(
            'ReportBodyBold',
            parent=body_style,
            fontName='Helvetica-Bold'
        )

        story = []
        
        # 1. Header (Hospital / Clinic Style layout table)
        header_data = [
            [Paragraph("<b>SMARTFIT HEALTH ANALYTICS</b><br/><font size=8 color='#718096'>AI-POWERED CLINICAL FIT REPORT</font>", ParagraphStyle('H1', parent=body_style, fontSize=14, leading=16, textColor=primary_color)),
             Paragraph(f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}<br/><b>Report ID:</b> SF-{user.id}-{int(datetime.now().timestamp())}", ParagraphStyle('H2', parent=body_style, alignment=2))]
        ]
        header_table = Table(header_data, colWidths=[3.75*inch, 3.75*inch])
        header_table.setStyle(TableStyle([
            ('LINEBELOW', (0,0), (-1,-1), 1.5, primary_color),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 15))
        
        # 2. Patient / User Info Table
        info_data = [
            [Paragraph("<b>PATIENT PROFILE</b>", bold_body_style), "", Paragraph("<b>HEALTH SCORE</b>", bold_body_style), ""],
            [Paragraph(f"<b>Name:</b> {user.name}", body_style), Paragraph(f"<b>Gender:</b> {user.gender}", body_style),
             Paragraph("<b>Score:</b>", body_style), Paragraph(f"<font size=14 color='#319795'><b>{health_stats['health_score']}/100</b></font>", body_style)],
            [Paragraph(f"<b>Age:</b> {user.age} yrs", body_style), Paragraph(f"<b>Height:</b> {user.height} cm", body_style),
             Paragraph(f"<b>Goal:</b>", body_style), Paragraph(f"<b>{user.goal}</b>", body_style)],
            [Paragraph(f"<b>Weight:</b> {user.weight} kg", body_style), Paragraph(f"<b>BMI:</b> {health_stats['bmi']} ({health_stats['bmi_category']})", body_style),
             "", ""]
        ]
        info_table = Table(info_data, colWidths=[2.2*inch, 2.2*inch, 1.3*inch, 1.8*inch])
        info_table.setStyle(TableStyle([
            ('SPAN', (0,0), (1,0)),
            ('SPAN', (2,0), (3,0)),
            ('BACKGROUND', (0,0), (-1,0), light_neutral),
            ('BOX', (0,0), (-1,-1), 1, colors.grey),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
            ('PADDING', (0,0), (-1,-1), 6),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 15))
        
        # 3. Clinical Metrics Table (BMR, TDEE, Calorie Requirements)
        story.append(Paragraph("Metabolic & Caloric Metrics", section_style))
        metabolic_data = [
            [Paragraph("<b>Metric</b>", bold_body_style), Paragraph("<b>Value</b>", bold_body_style), Paragraph("<b>Clinical Description</b>", bold_body_style)],
            [Paragraph("Basal Metabolic Rate (BMR)", body_style), Paragraph(f"{health_stats['bmr']} kcal", body_style), Paragraph("Energy expended at rest in a neutrally temperate environment.", body_style)],
            [Paragraph("Total Daily Energy Expenditure (TDEE)", body_style), Paragraph(f"{health_stats['tdee']} kcal", body_style), Paragraph("Estimated daily energy expenditure including moderate activity.", body_style)],
            [Paragraph("Recommended Daily Intake", body_style), Paragraph(f"{health_stats['daily_requirement']} kcal", body_style), Paragraph(f"Caloric intake targeted to safely achieve the goal: {user.goal}.", body_style)]
        ]
        metabolic_table = Table(metabolic_data, colWidths=[2.2*inch, 1.3*inch, 4.0*inch])
        metabolic_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), primary_color),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('BOTTOMPADDING', (0,0), (-1,0), 6),
            ('BOX', (0,0), (-1,-1), 1, primary_color),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
            ('PADDING', (0,0), (-1,-1), 6),
        ]))
        # Need to fix header text color in table styles
        for i in range(3):
            metabolic_data[0][i].style.textColor = colors.white
        story.append(metabolic_table)
        story.append(Spacer(1, 15))
        
        # 4. Net Calorie Balance & Trends
        story.append(Paragraph("Caloric Balance & Estimated Trends", section_style))
        net_calc = health_stats['net_calc']
        balance_data = [
            [Paragraph("<b>Intake (Consumed)</b>", bold_body_style), Paragraph("<b>Output (TDEE + Burned)</b>", bold_body_style), Paragraph("<b>Caloric Balance</b>", bold_body_style), Paragraph("<b>Projected Trend</b>", bold_body_style)],
            [Paragraph(f"{health_stats['total_consumed']} kcal", body_style), Paragraph(f"{net_calc['total_expenditure']} kcal", body_style), Paragraph(f"{net_calc['balance']} kcal", body_style), Paragraph(f"<b>{net_calc['trend']}</b>", bold_body_style)]
        ]
        balance_table = Table(balance_data, colWidths=[1.87*inch, 1.87*inch, 1.88*inch, 1.88*inch])
        balance_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), light_neutral),
            ('BOX', (0,0), (-1,-1), 1, colors.grey),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
            ('PADDING', (0,0), (-1,-1), 6),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ]))
        story.append(balance_table)
        
        trend_text = (
            f"Based on your daily caloric balance of {net_calc['balance']} kcal, you are in a "
            f"<b>{'Surplus' if net_calc['balance'] > 0 else 'Deficit'}</b>. This translates to an estimated weekly "
            f"weight change of <b>{net_calc['weekly_change_kg']} kg</b> and a monthly change of "
            f"<b>{net_calc['monthly_change_kg']} kg</b>.<br/><font size=8 color='#718096'><i>{net_calc['disclaimer']}</i></font>"
        )
        story.append(Spacer(1, 6))
        story.append(Paragraph(trend_text, body_style))
        
        # 5. Generate Matplotlib Chart and Embed It
        story.append(Spacer(1, 15))
        chart_path = PDFGenerator._generate_chart_image(health_stats, user.id)
        if chart_path and os.path.exists(chart_path):
            img = Image(chart_path, width=6.5*inch, height=2.8*inch)
            story.append(img)
            # Register clean-up of temporary files later or delete after build.
            
        story.append(Spacer(1, 15))
        
        # Page break if necessary or keep together recommendation elements
        recs_story = []
        recs_story.append(Paragraph("Smart Clinical Recommendations", section_style))
        
        # Food Recommendations
        food_recs = recommendations.get('food_recs', {})
        recs_story.append(Paragraph("<b>Food & Diet Suggestions:</b>", bold_body_style))
        for item in food_recs.get('items', []):
            recs_story.append(Paragraph(f"• <b>{item['name']}:</b> {item['reason']}", bullet_style))
            
        recs_story.append(Spacer(1, 5))
        # Exercise Recommendations
        workout_recs = recommendations.get('workout_recs', [])
        recs_story.append(Paragraph("<b>Recommended Workouts (Graph-Engine Match):</b>", bold_body_style))
        workout_names = [f"{w['name']} ({w['intensity']} intensity)" for w in workout_recs[:4]]
        recs_story.append(Paragraph(f"Recommended Exercise Routines: {', '.join(workout_names)}", bullet_style))
        
        recs_story.append(Spacer(1, 5))
        # General Lifestyle tips
        lifestyle_tips = recommendations.get('lifestyle_tips', [])
        recs_story.append(Paragraph("<b>Lifestyle & Hydration Adjustments:</b>", bold_body_style))
        for tip in lifestyle_tips:
            recs_story.append(Paragraph(f"• {tip}", bullet_style))
            
        story.append(KeepTogether(recs_story))
        
        # Build PDF
        doc.build(story)
        
        # Clean up temp image
        if chart_path and os.path.exists(chart_path):
            try:
                os.remove(chart_path)
            except OSError:
                pass

    @staticmethod
    def _generate_chart_image(health_stats, user_id):
        try:
            plt.figure(figsize=(10, 4.5))
            
            # Simple bar chart of Calories Consumed vs Required vs TDEE
            categories = ['Recommended Target', 'Calories Consumed', 'BMR (Resting)', 'TDEE (Active)']
            values = [
                health_stats['daily_requirement'],
                health_stats['total_consumed'],
                health_stats['bmr'],
                health_stats['tdee']
            ]
            colors_list = ['#4A5568', '#319795', '#ED8936', '#3182CE']
            
            plt.bar(categories, values, color=colors_list, width=0.5)
            plt.title('Caloric Balance & Energy Budget Summary (kcal)', fontsize=12, fontweight='bold', pad=15)
            plt.ylabel('Calories (kcal)', fontsize=10)
            plt.grid(axis='y', linestyle='--', alpha=0.5)
            
            # Annotate bars
            for i, val in enumerate(values):
                plt.text(i, val + 30, f"{int(val)} kcal", ha='center', va='bottom', fontsize=9, fontweight='bold')
                
            plt.tight_layout()
            
            # Temp path
            temp_filename = f"temp_chart_{user_id}_{int(datetime.now().timestamp())}.png"
            temp_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), temp_filename)
            plt.savefig(temp_path, dpi=150)
            plt.close()
            return temp_path
        except Exception as e:
            print(f"Error generating PDF chart: {str(e)}")
            return None
