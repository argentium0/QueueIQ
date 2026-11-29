import random
from locust import HttpUser, task, between

class StudentUser(HttpUser):
    wait_time = between(2, 4)

    def on_start(self):
        self.ticket_ref = None
        self.service_id = random.choice([1, 2])

    @task(3)
    def join_and_track(self):
        if not self.ticket_ref:
            # 1. Join queue
            response = self.client.post("/tickets", json={"service_id": self.service_id})
            if response.status_code == 201:
                data = response.json()
                self.ticket_ref = data.get("private_reference")
        else:
            # 2. Poll status
            response = self.client.get(f"/tickets/{self.ticket_ref}")
            if response.status_code == 200:
                data = response.json()
                # If finished, clear ref to simulate leaving
                if data.get("status") in ["COMPLETED", "CANCELLED", "SKIPPED"]:
                    self.ticket_ref = None
            elif response.status_code == 404:
                self.ticket_ref = None

    @task(1)
    def cancel_ticket(self):
        # Small probability of student cancelling
        if self.ticket_ref and random.random() < 0.1:
            self.client.post(f"/tickets/{self.ticket_ref}/cancel")
            self.ticket_ref = None

class PublicDisplayUser(HttpUser):
    wait_time = between(2, 3)

    @task
    def poll_display(self):
        self.client.get("/display")
