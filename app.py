import streamlit as st
import pandas as pd

# ---------------------------------------------------------
# 1. SETUP & CONFIGURATION (إعدادات النظام)
# ---------------------------------------------------------
st.set_page_config(page_title="Gears OS | PC Builder", layout="wide", page_icon="🦅")

# Google Sheet ID (From your URL)
SHEET_ID = '1gaOtdKqsb8RZHuJXA3INc_qw7oeXnVdEWh6ni7nvJjE'

# Function to load data from specific tabs
@st.cache_data(ttl=60) # Cache data for 60 seconds to save speed
def load_data(sheet_name):
    url = f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={sheet_name}'
    try:
        df = pd.read_csv(url)
        # Clean column names (remove spaces, lowercase)
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        return df
    except Exception as e:
        st.error(f"Error loading {sheet_name}: {e}")
        return pd.DataFrame()

# ---------------------------------------------------------
# 2. LOAD DATABASE (تحميل الداتا)
# ---------------------------------------------------------
df_cpu = load_data('CPUs')
df_gpu = load_data('GPUs')
df_mobo = load_data('Motherboards')
df_ram = load_data('Ram')
df_case = load_data('Cases')
df_psu = load_data('PSU')
df_storage = load_data('Storage')
df_cooler = load_data('Coolers')

# ---------------------------------------------------------
# 3. THE UI & LOGIC (واجهة المستخدم والمنطق)
# ---------------------------------------------------------
st.title("🦅 Gears OS | Smart PC Builder")
st.markdown("### ابني جهاز أحلامك بذكاء اصطناعي 🧠")

col1, col2 = st.columns([1, 1])

with col1:
    st.header("1. اختر القطع الأساسية")
    
    # --- Step 1: CPU ---
    # عرض المعالجات المتاحة
    cpu_options = df_cpu['name'].tolist()
    selected_cpu_name = st.selectbox("اختر المعالج (The Brain)", options=["None"] + cpu_options)
    
    selected_cpu = None
    if selected_cpu_name != "None":
        selected_cpu = df_cpu[df_cpu['name'] == selected_cpu_name].iloc[0]
        st.info(f"⚡ Socket: {selected_cpu['socket']} | Score: {selected_cpu['gaming_score']}")
        if pd.notna(selected_cpu['image_url']):
            st.image(selected_cpu['image_url'], width=150)

    # --- Step 2: Motherboard (Filtered) ---
    if selected_cpu is not None:
        # فلترة البوردات بناءً على السوكيت
        compatible_mobos = df_mobo[df_mobo['socket'] == selected_cpu['socket']]
        
        if compatible_mobos.empty:
            st.warning(f"⚠️ لا توجد لوحات أم متاحة للسوكيت {selected_cpu['socket']} في قاعدة البيانات.")
            selected_mobo = None
        else:
            mobo_options = compatible_mobos['name'].tolist()
            selected_mobo_name = st.selectbox("اختر اللوحة الأم (The Spine)", options=["None"] + mobo_options)
            
            selected_mobo = None
            if selected_mobo_name != "None":
                selected_mobo = compatible_mobos[compatible_mobos['name'] == selected_mobo_name].iloc[0]
                st.success(f"✅ Compatible: {selected_mobo['socket']} | RAM: {selected_mobo['ram_type']}")

    # --- Step 3: RAM (Filtered) ---
    selected_ram = None
    if 'selected_mobo' in locals() and selected_mobo is not None:
        # فلترة الرامات بناءً على النوع (DDR4/DDR5)
        compatible_rams = df_ram[df_ram['type'] == selected_mobo['ram_type']]
        ram_options = compatible_rams['name'].tolist()
        selected_ram_name = st.selectbox(f"اختر الرامات ({selected_mobo['ram_type']})", options=["None"] + ram_options)
        
        if selected_ram_name != "None":
            selected_ram = compatible_rams[compatible_rams['name'] == selected_ram_name].iloc[0]

    # --- Step 4: GPU ---
    gpu_options = df_gpu['name'].tolist()
    selected_gpu_name = st.selectbox("اختر كارت الشاشة (The Muscles)", options=["None"] + gpu_options)
    selected_gpu = None
    if selected_gpu_name != "None":
        selected_gpu = df_gpu[df_gpu['name'] == selected_gpu_name].iloc[0]
        st.write(f"🎮 VRAM: {selected_gpu['vram']} | Watts: {selected_gpu.get('min_watts', 0)}W")

# ---------------------------------------------------------
# 4. SYSTEM ANATOMIST ENGINE (محرك التحليل)
# ---------------------------------------------------------
with col2:
    st.header("📊 تحليل النظام (System Anatomy)")
    
    total_price = 0
    total_watts = 0
    
    # تجميع الأسعار
    if selected_cpu is not None: total_price += selected_cpu['price']
    if 'selected_mobo' in locals() and selected_mobo is not None: total_price += selected_mobo['price']
    if selected_ram is not None: total_price += selected_ram['price']
    if selected_gpu is not None: total_price += selected_gpu['price']
    
    # 🚨 LOGIC CHECK 1: BOTTLENECK (عنق الزجاجة)
    if selected_cpu is not None and selected_gpu is not None:
        cpu_score = selected_cpu['gaming_score']
        gpu_score = selected_gpu.get('gaming_score_1080p', 0) # Fallback to 0 if column missing
        
        # لو الكارت قوي جداً والمعالج ضعيف
        if (gpu_score - cpu_score) > 20:
            st.error(f"🚨 **Bottleneck Detected!** المعالج ({cpu_score} pts) ضعيف جداً مقارنة بكارت الشاشة ({gpu_score} pts). أنصحك بترقية المعالج.")
        
        # لو المعالج قوي جداً والكارت ضعيف (مش مشكلة بس خسارة فلوس)
        elif (cpu_score - gpu_score) > 30:
            st.warning(f"⚠️ **Note:** المعالج قوي جداً على هذا الكارت. يمكنك توفير المال واختيار معالج أرخص.")
        else:
            st.success("✨ **Perfect Balance!** التجميعة متوازنة بنسبة ممتازة.")

    # 🚨 LOGIC CHECK 2: INTEGRATED GRAPHICS
    if selected_cpu is not None and selected_gpu is None:
        has_igpu = str(selected_cpu.get('integrated_graphics', 'No')).lower()
        if has_igpu == 'no':
            st.error("🛑 **تحذير:** هذا المعالج لا يحتوي على كارت شاشة مدمج (F-Series). **يجب** شراء كارت شاشة خارجي وإلا لن تعمل الشاشة!")

    # 💰 TOTAL PRICE & BUY
    st.divider()
    st.metric(label="الميزانية الكلية (Total Budget)", value=f"{total_price:,.0f} EGP")
    
    if total_price > 0:
        st.markdown("### 🛒 روابط الشراء (Affiliate Links)")
        if selected_cpu is not None: st.markdown(f"- [شراء {selected_cpu['name']}]({selected_cpu.get('buy_link', '#')})")
        if selected_gpu is not None: st.markdown(f"- [شراء {selected_gpu['name']}]({selected_gpu.get('buy_link', '#')})")
        # Add other links...

# ---------------------------------------------------------
# 5. FOOTER
# ---------------------------------------------------------
st.markdown("---")
st.caption("Powered by Gears OS | Built with 🦅 System Anatomy")
