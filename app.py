import streamlit as st
from openai import OpenAI
from streamlit_js_eval  import streamlit_js_eval


st.set_page_config(page_title="streamlit chat", page_icon="💬")

st.title("Chat Bot")


if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False

if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0

if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False


def complete_setup():
    st.session_state.setup_complete = True

def show_feedback():
    st.session_state.feedback_shown = True


if not st.session_state.setup_complete:
    st.subheader("Personal Information", divider="rainbow")

    if "name" not in st.session_state:
        st.session_state["name"] = ""

    if "experience" not in st.session_state:
        st.session_state["experience"] = ""

    if "skills" not in st.session_state:
        st.session_state["skills"] = ""

    st.session_state["name"] = st.text_input(
        label="Name",
        max_chars=40,
        value=st.session_state["name"],
        placeholder="Enter your name",
    )

    st.session_state["experience"] = st.text_area(
        label="Experience",
        max_chars=200,
        value=st.session_state["experience"],
        placeholder="Describe your experience",
    )

    st.session_state["skills"] = st.text_area(
        label="Skills",
        max_chars=200,
        value=st.session_state["skills"],
        placeholder="List your Skills",
    )


    st.subheader("Company and Position", divider="rainbow")

    if "level" not in st.session_state:
        st.session_state["level"] = "Junior"

    if "position" not in st.session_state:
        st.session_state["position"] = "Data Scientist"

    if "company" not in st.session_state:
        st.session_state["company"] = "Amazon"

    col1, col2 = st.columns(2)

    with col1:
        st.session_state["level"] = st.radio(
            "Choose level",
            options=["Junior", "Mid-level", "Senior"],
        )

    with col2:
        st.session_state["position"] = st.selectbox(
            "Choose a position",
            (
                "Data Scientist",
                "Data engineer",
                "ML Engineer",
                "BI Analyst",
                "AI engineer",
                "Financial Analyst",
            ),
        )

    st.session_state["company"] = st.selectbox(
        "Choose a Company",
        (
            "Amazon",
            "Meta",
            "Udemy",
            "365 Company",
            "Nestle",
            "LinkedIn",
            "Spotify",
        ),
    )

    st.write(
        f"**Your Information**: {st.session_state['level']} "
        f"{st.session_state['position']} at {st.session_state['company']}"
    )

    name_valid = st.session_state["name"].strip() != ""
    experience_valid = st.session_state["experience"].strip() != ""
    skills_valid = st.session_state["skills"].strip() != ""

    if st.button("Start Interview"):

        if name_valid and experience_valid and skills_valid:
            complete_setup()
            st.rerun()

        else:
            st.error("Please fill all input fields.")


if st.session_state.setup_complete and not st.session_state.feedback_shown and not st.session_state.chat_complete :

    st.info(
        """
        Start by introducing yourself.
        """,
        icon="👋",
    )

    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    if "openai_model" not in st.session_state:
        st.session_state["openai_model"] = "gpt-4o"

    if  not  st.session_state.messages:
        st.session_state.messages = [
            {
                "role": "system",
                "content": (
                    f"You are an HR executive interviewing an interviewee called "
                    f"{st.session_state['name']}. "
                    f"The interviewee has this experience: {st.session_state['experience']}. "
                    f"The interviewee has these skills: {st.session_state['skills']}. "
                    f"You should interview him for the position of "
                    f"{st.session_state['level']} {st.session_state['position']} "
                    f"at {st.session_state['company']}."
                ),
            }
        ]

    # This shows all the messages on the screen
    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    
    if st.session_state.user_message_count < 5:
        

        if prompt := st.chat_input("Your Answer.", max_chars = 1000):
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.chat_message("user"):
                st.markdown(prompt)
            
            if st.session_state.user_message_count < 4:

                with st.chat_message("assistant"):
                    stream = client.chat.completions.create(
                        model=st.session_state["openai_model"],
                        messages=[
                            {"role": m["role"], "content": m["content"]}
                            for m in st.session_state.messages
                        ],
                        stream=True,
                    )

                    response = st.write_stream(stream)

                st.session_state.messages.append(
                    {"role": "assistant", "content": response}
                )
            
            st.session_state.user_message_count +=1

    if st.session_state.user_message_count >= 5:
        st.session_state.chat_complete = True


if st.session_state.chat_complete and not st.session_state.feedback_shown:
    if st.button("Get Feedback", on_click=show_feedback):
        st.write("Fetching feedback.......")


if st.session_state.feedback_shown:
    st.subheader("Feedback")

    conversation_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in st.session_state.messages])

    feedback_client = OpenAI(api_key = st.secrets["OPENAI_API_KEY"])

    feedback_completion = feedback_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": """You are a helpful tool that provides feedback on an interview performance.
             Before the Feedback give a score of 1 to 10.
             Follow this format:
             Overall Score: //Your score
             Feedback: //Here you put your feedback
             Give only the feedback do not ask any additional question.
             """},
            {"role": "user", "content": f"This is the interview you need to evaluate. Keep in mind that you are only a tool. And shouldn't engage in conversation {conversation_history}"}
            
        ]
    )


    st.write(feedback_completion.choices[0].message.content)
    

    if st.button("Restart Interview", type ="primary"):
        streamlit_js_eval(js_expressions="parent.window.location.reload()")
























