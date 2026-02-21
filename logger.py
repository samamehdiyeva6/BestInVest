import logging

logging.basicConfig(
    filename='system_audit.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def log_event(user_id, action):
    logging.info(f"User: {user_id} | Action: {action}")
    print(f"LOG: {user_id} performed {action}")