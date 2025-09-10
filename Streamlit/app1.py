import streamlit as st
import pandas as pd
from PIL import Image


st.title("Streamlit Demo: Inputs & Files")

st.sidebar.title("Sidebar Menu")
st.sidebar.write("This is just a sidebar without inputs.")

name = st.text_input("Name")
color = st.selectbox("Favorite Color", ["Red", "Green", "Blue"])
hobbies = st.multiselect("Hobbies", ["Reading", "Music", "Sports"])
file = st.file_uploader("Upload a File")
files = st.file_uploader("Upload Multiple Files", accept_multiple_files=True)
button = st.button("Submit")

if button:
    st.write(f"Hello {name or 'Guest'}! Your color is {color} and hobbies are {', '.join(hobbies)}.")

if file:
    st.write("Single File:", file.name)
    if file.type.startswith("image"):
        st.image(Image.open(file))
    elif file.type == "text/plain":
        st.text(file.read().decode("utf-8"))

if files:
    st.write("Multiple Files:")
    for f in files:
        st.write(f.name)