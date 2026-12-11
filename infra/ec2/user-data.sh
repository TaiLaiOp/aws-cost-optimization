#!/bin/bash

dnf install -y httpd

systemctl enable httpd
systemctl start httpd

echo "<h1>Cost Optimization Project</h1>" > /var/www/html/index.html

echo "<p>AWS Academy Learner Lab - Week 1</p>" >> /var/www/html/index.html

echo "<p>Student ID: 25110271</p>" >> /var/www/html/index.html
