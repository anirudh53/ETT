Background:
-----------
EchoEdge is a conceptual home insurance company serving as a customer scenario for this exercise.
We have developed several models to analyze emails and identify the relevant entities involved in customer interactions.
Your task is to evaluate these models to determine which performs best.

Provided Files:
---------------
echo_edge_model.py: The conceptual data model for our customer, EchoEdge.
entity_linking_task.py: Contains the model implementations for entity detection. This file includes a base class for
all task implementations and 3 example implementations. Note that the implementations are quite trivial, but the actual
tasks will use the unstructured text for entity detection, as well as the structured data provided by the customer.
learning_example.json: A sample of the learning data provided by the customer.
predict_example.json: A sample of the test case, complete with expected predictions and confidence levels.
entity_linking_task_evaluation.py: The evaluation script you will modify to assess the models. This script will execute
the learning and prediction processes for each model and output the prediction accuracy.

Exercise Tasks:
--------------
1. Construct a Sample Dataset:

Create a dataset with at least 100 accounts using the provided examples. Document your method for building this dataset,
noting any outliers or specific attributes you included to thoroughly test the models' robustness.

2. Develop a Test Set:
Based on the provided examples, develop a test set. Explain how you designed the test dataset and determine its
appropriate size to effectively evaluate the models.

3. Modify and Utilize the Evaluation Script:
Adapt the entity_linking_task_evaluation.py script to employ your datasets. Propose and implement a scoring system to
effectively assess the models. Discuss the metrics you chose and your rationale behind them.

Guidelines:
-----------
You may use any resources, including datasets, OpenAI's ChatGPT, or other online tools. Use of these resources is
encouraged to enhance your solution.
Feel free to modify any provided code, but please ensure that you clearly explain your changes.

Good luck with the exercise! We look forward to seeing your innovative approaches to evaluating our models :)

