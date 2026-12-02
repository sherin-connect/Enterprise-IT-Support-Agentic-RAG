from app.rag.workflow import app

graph = app.get_graph()

png_data = graph.draw_mermaid_png()

with open("workflow.png", "wb") as f:
    f.write(png_data)

print("Workflow image created: workflow.png")