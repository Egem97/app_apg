import io
import base64
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
import plotly.graph_objects as go
import plotly.io as pio
import pandas as pd

class DashboardPDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
    def setup_custom_styles(self):
        """Configurar estilos personalizados para el PDF"""
        # Título principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#094782')
        ))
        
        # Subtítulo
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            alignment=TA_LEFT,
            textColor=colors.HexColor('#0b72d7')
        ))
        
        # Texto explicativo
        self.styles.add(ParagraphStyle(
            name='ExplanationText',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            alignment=TA_JUSTIFY,
            leftIndent=0.2*inch
        ))
        
        # Texto de resumen
        self.styles.add(ParagraphStyle(
            name='SummaryText',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=8,
            alignment=TA_LEFT,
            textColor=colors.HexColor('#666666')
        ))

    def create_header(self, story):
        """Crear encabezado del reporte"""
        # Título principal
        title = Paragraph("📊 Reporte de Análisis Financiero", self.styles['CustomTitle'])
        story.append(title)
        
        # Subtítulo con fecha
        current_date = datetime.now().strftime("%d de %B de %Y")
        subtitle = Paragraph(f"Comparativo Presupuesto vs Ejecutado - {current_date}", self.styles['CustomSubtitle'])
        story.append(subtitle)
        
        story.append(Spacer(1, 20))

    def create_executive_summary(self, story, data_summary):
        """Crear resumen ejecutivo"""
        story.append(Paragraph("📋 Resumen Ejecutivo", self.styles['CustomSubtitle']))
        
        summary_text = f"""
        Este reporte presenta un análisis comparativo entre el presupuesto planificado y los gastos ejecutados 
        para el período seleccionado. Los datos incluyen información detallada por categorías de costos y 
        tendencias temporales que permiten identificar desviaciones y oportunidades de optimización.
        
        <b>Datos del período analizado:</b><br/>
        • Total Presupuestado: ${data_summary.get('total_presupuesto', 0):,.2f}<br/>
        • Total Ejecutado: ${data_summary.get('total_ejecutado', 0):,.2f}<br/>
        • Variación: {data_summary.get('variacion_porcentual', 0):.1f}%<br/>
        • Número de categorías analizadas: {data_summary.get('num_categorias', 0)}
        """
        
        story.append(Paragraph(summary_text, self.styles['ExplanationText']))
        story.append(Spacer(1, 20))

    def add_chart_to_pdf(self, story, fig, title, explanation):
        """Agregar gráfico con explicación al PDF"""
        # Título del gráfico
        story.append(Paragraph(title, self.styles['CustomSubtitle']))
        
        if fig is not None:
            try:
                # Convertir gráfico Plotly a imagen
                img_bytes = pio.to_image(fig, format="png", width=600, height=400, scale=2)
                img = Image(io.BytesIO(img_bytes), width=6*inch, height=4*inch)
                story.append(img)
            except Exception as e:
                print(f"Error convirtiendo gráfico a imagen: {e}")
                # Agregar mensaje de error en lugar del gráfico
                error_msg = Paragraph(
                    "<i>Error: No se pudo generar el gráfico para esta sección.</i>",
                    self.styles['SummaryText']
                )
                story.append(error_msg)
        else:
            # Agregar mensaje cuando no hay gráfico disponible
            no_chart_msg = Paragraph(
                "<i>Gráfico no disponible para esta sección.</i>",
                self.styles['SummaryText']
            )
            story.append(no_chart_msg)
        
        # Explicación del gráfico
        story.append(Paragraph("<b>Análisis:</b>", self.styles['Normal']))
        story.append(Paragraph(explanation, self.styles['ExplanationText']))
        story.append(Spacer(1, 20))

    def add_data_table(self, story, df, title, explanation):
        """Agregar tabla de datos al PDF"""
        story.append(Paragraph(title, self.styles['CustomSubtitle']))
        
        if df is not None and len(df) > 0:
            try:
                # Preparar datos para la tabla
                data = [df.columns.tolist()]  # Headers
                for _, row in df.iterrows():
                    data.append(row.tolist())
                
                # Crear tabla
                table = Table(data, repeatRows=1)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#094782')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(table)
            except Exception as e:
                print(f"Error creando tabla: {e}")
                no_table_msg = Paragraph(
                    "<i>Error: No se pudo generar la tabla para esta sección.</i>",
                    self.styles['SummaryText']
                )
                story.append(no_table_msg)
        else:
            # Agregar mensaje cuando no hay datos disponibles
            no_data_msg = Paragraph(
                "<i>No hay datos disponibles para mostrar en esta tabla.</i>",
                self.styles['SummaryText']
            )
            story.append(no_data_msg)
        
        story.append(Paragraph(explanation, self.styles['ExplanationText']))
        story.append(Spacer(1, 20))

    def generate_dashboard_pdf(self, charts_data, tables_data, summary_data):
        """Generar PDF completo del dashboard"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        story = []
        
        # Encabezado
        self.create_header(story)
        
        # Resumen ejecutivo
        self.create_executive_summary(story, summary_data)
        
        # Gráfico comparativo principal
        if 'main_chart' in charts_data:
            self.add_chart_to_pdf(
                story, 
                charts_data['main_chart'], 
                "📊 Gráfico Comparativo Principal",
                """Este gráfico muestra la comparación directa entre el presupuesto planificado y los gastos 
                ejecutados por categoría. Las barras azules representan el presupuesto asignado, mientras que 
                las barras azul claro muestran los gastos reales. Esta visualización permite identificar 
                rápidamente las categorías con mayor desviación presupuestaria y aquellas que se mantienen 
                dentro de los parámetros planificados."""
            )
        
        # Tabla de datos principales
        if 'main_table' in tables_data:
            main_table_df = None
            if tables_data['main_table']:
                try:
                    main_table_df = pd.DataFrame(tables_data['main_table'])
                except Exception as e:
                    print(f"Error creando DataFrame de tabla principal: {e}")
            
            self.add_data_table(
                story,
                main_table_df,
                "📋 Detalle por Categorías",
                """Esta tabla presenta el desglose detallado de cada categoría de costos, mostrando los montos 
                presupuestados versus los ejecutados. Los valores están formateados en dólares americanos y 
                permiten un análisis granular de cada línea presupuestaria."""
            )
        
        # Gráficos de predicción (si existen)
        prediction_charts = charts_data.get('prediction_charts', {})
        has_valid_predictions = any(chart for chart in prediction_charts.values() if chart is not None)
        
        if has_valid_predictions:
            story.append(PageBreak())
            story.append(Paragraph("🔮 Análisis Predictivo", self.styles['CustomSubtitle']))
            
            pred_explanation = """Los siguientes gráficos muestran las predicciones para las próximas 3 semanas 
            basadas en algoritmos de análisis de series temporales. Se utilizan tres metodologías diferentes:
            
            • <b>Media Móvil con Tendencia:</b> Utiliza promedios históricos ajustados por tendencia
            • <b>Suavizado Exponencial:</b> Pondera más los datos recientes para la predicción
            • <b>Regresión Lineal:</b> Identifica patrones lineales en los datos históricos
            
            Estas predicciones son herramientas de apoyo para la planificación y deben considerarse junto 
            con otros factores del negocio."""
            
            story.append(Paragraph(pred_explanation, self.styles['ExplanationText']))
            story.append(Spacer(1, 15))
            
            for chart_key, chart_fig in prediction_charts.items():
                variable_name = chart_key.replace('_', ' ').title()
                self.add_chart_to_pdf(
                    story,
                    chart_fig,  # Puede ser None, la función add_chart_to_pdf lo maneja
                    f"📈 Predicciones - {variable_name}",
                    f"""Este gráfico muestra las predicciones para {variable_name} utilizando los tres 
                    algoritmos mencionados. La línea sólida representa los datos históricos, mientras que 
                    las líneas punteadas muestran las proyecciones futuras. La convergencia o divergencia 
                    entre los algoritmos indica el nivel de certidumbre de las predicciones."""
                )
        else:
            # Agregar nota si no hay predicciones disponibles
            story.append(PageBreak())
            story.append(Paragraph("🔮 Análisis Predictivo", self.styles['CustomSubtitle']))
            no_predictions_msg = """No hay datos suficientes para generar predicciones en este período. 
            Las predicciones requieren datos históricos de KG_PROCESADOS y KG_EXPORTABLES con información 
            de semanas para poder aplicar los algoritmos de series temporales."""
            story.append(Paragraph(no_predictions_msg, self.styles['ExplanationText']))
            story.append(Spacer(1, 20))
        
        # Conclusiones y recomendaciones
        story.append(PageBreak())
        story.append(Paragraph("📝 Conclusiones y Recomendaciones", self.styles['CustomSubtitle']))
        
        conclusions = self.generate_conclusions(summary_data)
        story.append(Paragraph(conclusions, self.styles['ExplanationText']))
        
        # Footer
        story.append(Spacer(1, 30))
        footer_text = f"""
        <i>Reporte generado automáticamente el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}.<br/>
        Sistema de Análisis Financiero - Versión 1.0</i>
        """
        story.append(Paragraph(footer_text, self.styles['SummaryText']))
        
        # Construir PDF
        doc.build(story)
        buffer.seek(0)
        return buffer

    def generate_conclusions(self, summary_data):
        """Generar conclusiones automáticas basadas en los datos"""
        total_ppto = summary_data.get('total_presupuesto', 0)
        total_ejec = summary_data.get('total_ejecutado', 0)
        variacion = summary_data.get('variacion_porcentual', 0)
        
        if variacion > 10:
            status = "sobreejecución significativa"
            recommendation = "Se recomienda revisar los procesos de control presupuestario y identificar las causas del exceso en el gasto."
        elif variacion > 5:
            status = "ligera sobreejecución"
            recommendation = "Monitorear de cerca las categorías con mayor desviación para evitar que la tendencia se mantenga."
        elif variacion < -10:
            status = "subejecución significativa"
            recommendation = "Evaluar si la subejecución responde a eficiencias operativas o a demoras en la implementación de proyectos."
        elif variacion < -5:
            status = "ligera subejecución"
            recommendation = "Verificar el progreso de los proyectos planificados y ajustar las proyecciones si es necesario."
        else:
            status = "ejecución dentro de parámetros normales"
            recommendation = "Mantener el nivel actual de control y seguimiento presupuestario."
        
        conclusions = f"""
        <b>Análisis General:</b><br/>
        El análisis del período muestra una {status} con una variación del {variacion:.1f}% 
        respecto al presupuesto planificado.
        
        <b>Recomendaciones:</b><br/>
        {recommendation}
        
        <b>Próximos Pasos:</b><br/>
        • Revisar mensualmente las categorías con mayor desviación<br/>
        • Actualizar las proyecciones basándose en las tendencias identificadas<br/>
        • Implementar alertas tempranas para desviaciones superiores al 15%<br/>
        • Considerar los factores estacionales en futuras planificaciones
        """
        
        return conclusions

def create_pdf_from_dashboard_data(filtered_data, charts, summary_data):
    """Función principal para crear PDF desde los datos del dashboard"""
    generator = DashboardPDFGenerator()
    
    # Preparar datos de gráficos
    charts_data = {
        'main_chart': charts.get('main_chart'),
        'prediction_charts': charts.get('prediction_charts', {})
    }
    
    # Preparar datos de tablas
    tables_data = {}
    if filtered_data and 'main_table_data' in filtered_data and filtered_data['main_table_data']:
        try:
            main_table_df = pd.DataFrame(filtered_data['main_table_data'])
            if len(main_table_df) > 0:
                tables_data['main_table'] = main_table_df
        except Exception as e:
            print(f"Error creando DataFrame para tabla principal: {e}")
            tables_data['main_table'] = pd.DataFrame()
    
    return generator.generate_dashboard_pdf(charts_data, tables_data, summary_data)