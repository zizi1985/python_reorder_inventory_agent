import schedule
import time

def say_hi():
    print("Hello, schedule is working!")

schedule.every(2).seconds.do(say_hi)

while True:
    schedule.run_pending()
    time.sleep(1)
