"""
Streamlit web application for the ISY503 Assessment 3 sentiment analysis system.

The application allows a user to enter an English product review and obtain
a Positive or Negative sentiment prediction from the fine-tuned GPT-2 model.

Contribution separation:
- Renato: model training and reusable inference module (src/inference.py).
- Oscar: independent model evaluation, error analysis, ethical/robustness
  testing, and the Streamlit user interface implemented in this file.

The interface includes safeguards informed by the independent evaluation,
such as the 512-token input limit and explanations about model confidence
and binary classification limitations.
"""

import streamlit as st


# ---------------------------------------------------------------------------
# 1. Page configuration
# ---------------------------------------------------------------------------
# Configure the browser tab and general Streamlit page layout.
# A centred layout is sufficient because this application has one main task:
# entering a review and interpreting the resulting sentiment prediction.
st.set_page_config(
    page_title="Amazon Review Sentiment Analyzer",
    page_icon="💬",
    layout="centered",
)


# ---------------------------------------------------------------------------
# 2. Import the trained model inference component
# ---------------------------------------------------------------------------
# The prediction logic is kept separate from the user interface.
# Renato developed src/inference.py as part of the model-training component.
# This app reuses that function rather than duplicating the model code.
#
# The try/except also allows this branch to fail clearly while Renato's
# inference module is still waiting to be merged into the shared repository.
try:
    from src.inference import MAX_LENGTH, predict_sentiment, tokenizer

except ModuleNotFoundError:
    st.error(
        "The inference module is not available in this branch yet. "
        "The model-training pull request must be merged before the app "
        "can perform predictions."
    )
    st.stop()


# ---------------------------------------------------------------------------
# 3. Application header
# ---------------------------------------------------------------------------
st.title("Amazon Review Sentiment Analyzer")

st.write(
    "Enter an English product review to obtain a sentiment prediction "
    "from our fine-tuned GPT-2 model."
)

# The model was trained for binary sentiment classification.
# It does not contain a Neutral or Mixed class.
st.caption(
    "The model performs binary sentiment classification: "
    "Positive or Negative."
)


# ---------------------------------------------------------------------------
# 4. Review input and demonstration examples
# ---------------------------------------------------------------------------
# Store the review text in Streamlit session state so that example buttons
# can populate the text area automatically during demonstrations.
if "review_text" not in st.session_state:
    st.session_state.review_text = ""


# This helper function updates the review input when an example button
# is selected. Using session state avoids manually retyping demonstration
# reviews during testing or the assessment presentation.
def load_example(example_text):
    st.session_state.review_text = example_text


# Provide a small set of examples representing different sentiment cases.
# These examples are for interface demonstration only and are not part of
# the model evaluation dataset.
st.write("**Try an example:**")

example_col1, example_col2, example_col3 = st.columns(3)

with example_col1:
    st.button(
        "👍 Positive",
        on_click=load_example,
        args=(
            "This product is amazing, works perfectly and I would definitely recommend it.",
        ),
        use_container_width=True,
    )

with example_col2:
    st.button(
        "👎 Negative",
        on_click=load_example,
        args=(
            "Terrible quality. It stopped working after one day and I would not recommend it.",
        ),
        use_container_width=True,
    )

with example_col3:
    st.button(
        "⚖️ Mixed",
        on_click=load_example,
        args=(
            "The screen looks great, but the battery life is disappointing.",
        ),
        use_container_width=True,
    )


# A text area allows the user to enter or edit a complete product review.
# The key connects the widget to the session-state value used by the
# demonstration buttons above.
review = st.text_area(
    "Review text",
    height=180,
    placeholder=(
        "Example: This product works really well "
        "and I would recommend it."
    ),
    key="review_text",
)


# Remove leading and trailing whitespace so that an input containing only
# spaces is not treated as a valid review.
clean_review = review.strip()


# ---------------------------------------------------------------------------
# 5. GPT-2 token counting
# ---------------------------------------------------------------------------
# GPT-2 works with tokens rather than characters or words.
# Therefore, a character limit would not accurately represent the amount
# of text that the model can process.
#
# The independent evaluation found noticeably lower performance for reviews
# longer than 512 tokens. The inference module can truncate long reviews,
# but doing so silently could remove important information from the text.
#
# For this reason, the app counts tokens BEFORE inference and blocks reviews
# that exceed the model's 512-token maximum instead of silently truncating.
if clean_review:
    token_ids = tokenizer(
        clean_review,
        add_special_tokens=False,
        truncation=False,
        verbose=False,
    )["input_ids"]

    token_count = len(token_ids)

else:
    token_count = 0


# Display the token count so that the user can understand how close the
# review is to the model's supported input limit.
st.caption(f"GPT-2 tokens: {token_count} / {MAX_LENGTH}")

# ---------------------------------------------------------------------------
# 6. Input-length safeguards
# ---------------------------------------------------------------------------
# Reviews above the model limit are blocked rather than automatically
# shortened. This makes the preprocessing behaviour visible to the user.
if token_count > MAX_LENGTH:
    st.error(
        f"This review contains {token_count} GPT-2 tokens. "
        f"The maximum supported length is {MAX_LENGTH} tokens. "
        "Please shorten the review before analysing it."
    )

# Give the user an early warning when the review is close to the limit.
elif token_count > 0.9 * MAX_LENGTH:
    st.warning(
        "This review is close to the 512-token limit."
    )


# The analysis button is enabled only when:
# 1. the review contains actual text, and
# 2. the review does not exceed the model's token limit.
can_analyse = bool(clean_review) and token_count <= MAX_LENGTH


# ---------------------------------------------------------------------------
# 7. Sentiment prediction
# ---------------------------------------------------------------------------
# The model is called only after the input has passed the validation checks.
if st.button(
    "Analyse sentiment",
    type="primary",
    disabled=not can_analyse,
):
    try:
        with st.spinner("Analysing review..."):
            result = predict_sentiment(clean_review)

        # The inference module returns:
        # - the predicted class label,
        # - the confidence score for that class,
        # - scores for both Positive and Negative classes.
        label = result["label"]
        confidence = result["confidence"]
        probabilities = result["probabilities"]

        st.divider()


        # -------------------------------------------------------------------
        # 8. Main prediction result
        # -------------------------------------------------------------------
        # The interface deliberately uses the wording "Predicted sentiment"
        # rather than presenting the output as objective ground truth.
        if label == "POSITIVE":
            st.success("Predicted sentiment: Positive")

        else:
            st.error("Predicted sentiment: Negative")


        # -------------------------------------------------------------------
        # 9. Model confidence
        # -------------------------------------------------------------------
        # Independent evaluation showed that some incorrect predictions were
        # produced with very high confidence. Therefore, this value is labelled
        # "Model confidence score" rather than "probability of being correct".
        st.metric(
            "Model confidence score",
            f"{confidence:.2%}",
        )


        # -------------------------------------------------------------------
        # 10. Individual class scores
        # -------------------------------------------------------------------
        st.subheader("Class scores")

        positive_score = probabilities.get("POSITIVE", 0.0)
        negative_score = probabilities.get("NEGATIVE", 0.0)

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Positive",
                f"{positive_score:.2%}",
            )

        with col2:
            st.metric(
                "Negative",
                f"{negative_score:.2%}",
            )


    # If inference fails, the app provides a readable message rather than
    # stopping with an unhandled Python exception.
    except Exception as exc:
        st.error(
            "The prediction could not be completed. "
            f"Technical details: {exc}"
        )


# ---------------------------------------------------------------------------
# 11. Responsible interpretation of predictions
# ---------------------------------------------------------------------------
# These explanations are included because the system should communicate
# model limitations rather than presenting AI outputs as unquestionable facts.
st.divider()

with st.expander("How should I interpret this result?"):
    st.markdown(
        """
        - **Predicted sentiment is not ground truth.** It is the model's
          classification of the review.

        - **Model confidence is not certainty.** A high confidence score
          does not guarantee that a prediction is correct.

        - The classifier supports only **Positive** and **Negative** labels.
          Neutral or mixed reviews may therefore be forced into one of
          these two categories.

        - Reviews containing more than **512 GPT-2 tokens** are blocked
          instead of being silently truncated.
        """
    )


# ---------------------------------------------------------------------------
# 12. Evaluation findings
# ---------------------------------------------------------------------------
# The interface communicates selected findings from Oscar's independent
# evaluation so that users can understand the model's demonstrated behaviour.
#
# The handcrafted stress-test findings are described as exploratory rather
# than as representative model accuracy.
with st.expander("Evaluation findings"):
    st.markdown(
        """
        Independent evaluation on the held-out test set produced:

        - **Accuracy:** 94.48%
        - **F1 score:** 94.44%
        - **Test reviews:** 1,178
        - **Misclassified reviews:** 65

        Performance varied across product domains and decreased for reviews
        longer than 512 tokens.

        Exploratory stress testing also identified potential difficulties
        with sarcasm, slang, idiomatic expressions and complex negation.

        These handcrafted stress-test examples were used to explore possible
        weaknesses and should not be interpreted as a representative benchmark
        of overall model accuracy.
        """
    )


# ---------------------------------------------------------------------------
# 13. Model scope
# ---------------------------------------------------------------------------
# The application defines the context in which the model was evaluated.
# Performance should not automatically be assumed to generalise to unrelated
# domains or different types of text.
with st.expander("Model scope"):
    st.markdown(
        """
        The model was developed for **English Amazon product-review
        sentiment classification**.

        The project evaluation data includes reviews from:

        - Books
        - DVD
        - Electronics
        - Kitchen & Housewares

        Performance on substantially different text types or domains has
        not been established.
        """
    )


# ---------------------------------------------------------------------------
# 14. Application footer
# ---------------------------------------------------------------------------
st.caption(
    "ISY503 – Intelligent Systems | Assessment 3 | "
    "GPT-2 Sentiment Classification"
)
