import gradio as gr
import google.generativeai as genai

# 🔑 Configure Gemini (set your API key as env variable)
genai.configure(api_key="AIzaSyCjuxxtNrdu-PFbk8bfSoLD89xbwA8gzlQ")

# Function to call Gemini
def gemini_summarize(text, n_sentences=3):
    if not text.strip():
        return "⚠️ Please enter some text to summarize."
        
    try:
        prompt = f"Summarize the following text in about {n_sentences} sentences:\n\n{text}"
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"❌ Error: {e}"

# Gradio UI
with gr.Blocks(title="Gemini Summarizer") as demo:
    gr.Markdown("## 🌟 Gemini-Powered Summarizer")

    inp = gr.Textbox(lines=12, placeholder="Paste or type your text here...", label="Input Text")
    n = gr.Slider(1, 8, value=3, step=1, label="Number of sentences in summary")
    btn = gr.Button("Summarize")
    out = gr.Textbox(lines=8, label="Summary")

    btn.click(fn=gemini_summarize, inputs=[inp, n], outputs=out)

if __name__ == "__main__":
    demo.launch()
