#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ARL 灯塔批量删除任务工具（最新版接口适配）
适用于 ARL v2.5+ / 2025-2026 最新版本
功能：自动登录 → 拉取全量任务 → 批量停止 → 批量删除
"""

import json
import requests

# 关闭 SSL 警告
requests.packages.urllib3.disable_warnings()

class ARLTaskCleaner:
    def __init__(self, base_url, username, password):
        self.base_url = base_url
        self.username = username
        self.password = password
        self.token = self.get_token()

    def get_token(self):
        """登录 ARL 并获取 Token"""
        url = f"{self.base_url}/api/user/login"
        data = {"username": self.username, "password": self.password}
        resp = requests.post(url, json=data, verify=False, timeout=10)
        return resp.json()["data"]["token"]

    def get_all_task_ids(self):
        """获取所有任务 ID（自动分页）"""
        headers = {"Token": self.token}
        task_ids = []
        page = 1

        while True:
            url = f"{self.base_url}/api/task/?page={page}&size=100"
            resp = requests.get(url, headers=headers, verify=False, timeout=10)
            tasks = resp.json().get("items", [])

            if not tasks:
                break

            for task in tasks:
                task_ids.append(task["_id"])

            page += 1

        return task_ids

    def batch_delete_tasks(self, task_ids):
        """批量停止 + 删除任务"""
        if not task_ids:
            print("[+] 无任务需要删除")
            return

        headers = {
            "Token": self.token,
            "Content-Type": "application/json"
        }
        data = {"task_id": task_ids}

        # 批量停止任务
        requests.post(
            f"{self.base_url}/api/task/batch_stop/",
            json=data, headers=headers, verify=False
        )

        # 批量删除任务
        resp = requests.post(
            f"{self.base_url}/api/task/delete/",
            json=data, headers=headers, verify=False
        )

        print(f"[+] 删除结果：{resp.text}")

if __name__ == "__main__":
    # ===================== 配置信息 =====================
    BASE_URL = "https://xxx:5003"
    USERNAME = "xxx"
    PASSWORD = "xxx"
    # ====================================================

    print("=" * 60)
    print("           ARL 灯塔一键清空所有任务工具")
    print("           适配 2025-2026 最新版 ARL 接口")
    print("=" * 60)

    arl = ARLTaskCleaner(BASE_URL, USERNAME, PASSWORD)
    print(f"[+] 登录成功 Token: {arl.token[:20]}...")

    task_ids = arl.get_all_task_ids()
    print(f"[+] 共找到 {len(task_ids)} 个任务")

    arl.batch_delete_tasks(task_ids)
    print("[+] 全部任务已清空完成！")
