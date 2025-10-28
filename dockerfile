FROM public.ecr.aws/lambda/python:3.10

# Install dependencies first for better caching
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt -f https://download.pytorch.org/whl/torch_stable.html

# Copy only necessary app files to Lambda's root
COPY app/main.py ./
COPY app/lambda_handler.py ./
COPY app/templates/ ./templates/
# Copy only the required model snapshot folder
COPY models--google--gemma-3-270m-it/snapshots/ac82b4e820549b854eebf28ce6dedaf9fdfa17b3/ ./models--google--gemma-3-270m-it/snapshots/ac82b4e820549b854eebf28ce6dedaf9fdfa17b3/

ENV MODEL_PATH=./models--google--gemma-3-270m-it/snapshots/ac82b4e820549b854eebf28ce6dedaf9fdfa17b3

CMD ["lambda_handler.handler"]