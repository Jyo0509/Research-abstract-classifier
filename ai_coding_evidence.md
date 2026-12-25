# AI-Assisted Coding Evidence
## Research Abstract Topic Classifier

### 1. Objective
To demonstrate how AI assistance was used during development, debugging and testing of the Research Abstract Topic Classifier.

### 2. AI Tool Used
ChatGPT was used as a coding assistant to understand Python code, analyse errors, suggest corrections and improve the application's validation logic.

### 3. Bug Identified
During unit testing, the test test_invented_tags_rejected identified an issue with the validation of AI-generated taxonomy tags.

The application needed to reject invalid topic labels instead of accepting invented categories.

### 4. AI-Assisted Debugging
ChatGPT was used to:
- Analyse the failed unit test.
- Understand the existing tag-validation function.
- Suggest improvements to taxonomy validation.
- Explain how unknown tags should be handled.
- Guide the implementation and testing process.

### 5. Code Improvement
The validate_tag_output() function in core.py was improved to:
- Normalise tag names for comparison.
- Match generated tags against the predefined taxonomy.
- Identify unknown taxonomy tags.
- Reject outputs containing only unknown tags.
- Remove duplicate valid tags.
- Limit the output to a maximum of three tags.
- Validate summary presence and word count.

### 6. Testing and Verification
The project was tested using:

python -m pytest -q

Latest recorded result:
- Passed: 23
- Failed: 0
- Total: 23

### 7. Learning Outcome
This debugging experience improved my understanding of Python functions, exception handling, validation logic and unit testing.

I learned that AI-generated code suggestions must be reviewed, implemented carefully and verified through actual tests.