# string = 'I love coding'
# reversed_words = [word[::-1] for word in string.split()]
# result = ' '.join(reversed_words)
# print(result)
#
#
# string = '{[()]}'
# stack = string.split()
#
#
# # implementing queues using stack
#
#
# class QueueUsingStacks:
#     def __init__(self):
#         self.stack1 = []
#         self.stack2 = []
#
#     def enqueue(self,item):
#         self.stack1.append(item)
#
#     def dequeue(self):
#         if self.stack1 == [] and self.stack2 == []:
#             return "Queue is empty"
#         if self.stack2 == []:
#             while(self.stack1[-1] != ''):
#                 temp = self.stack1.pop()
#                 self.stack2.append(temp)
#         return self.stack2.pop()
#
#     def empty(self):
#         return self.stack1 == [] and self.stack2 == []
#
#     def size(self):
#         return len(self.stack1)
#
#
# if __name__ == "__main__":
#     queue = QueueUsingStacks()
#     queue.enqueue(1)
#     queue.enqueue(2)
#     queue.enqueue(3)
#
#     print(f"Size: {queue.size()}")
#     print(f"Empty: {queue.empty()}")
#
#     # Test dequeue
#     print(f"Dequeued: {queue.dequeue()}")
#     print(f"Dequeued: {queue.dequeue()}")
#
#     # Add more items
#     queue.enqueue(4)
#     queue.enqueue(5)
#
#     print(f"Size: {queue.size()}")  # Should be 3
#     print(f"Dequeued: {queue.dequeue()}")  # Should be 3
#     print(f"Dequeued: {queue.dequeue()}")  # Should be 4
#     print(f"Dequeued: {queue.dequeue()}")  # Should be 5
#
#     print(f"Empty: {queue.empty()}")  # Should be True
#     print(f"Dequeued: {queue.dequeue()}")  #
# Create an instance of PrintingJob
#
# class PrintingJob:
#     def __init__(self):
#         self.queue = []
#
#     def add_job(self, filename, user_id):
#         job = (filename, user_id)
#         self.queue.append(job)
#         print(f'File {filename} of {user_id} added to queue')
#
#     def get_next_job(self):
#         if len(self.queue) == 0:
#             return "Empty queue. No jobs found"
#         else:
#             return self.queue[0]
#
#     def mark_job_completed(self):
#         if len(self.queue) > 0:
#             job = self.queue.pop(0)
#             print(f'File {job[0]} of {job[1]} marked complete')
#         else:
#             print("No job to mark complete")
#
#     def get_pending_jobs_count(self):
#        return len(self.queue)
#
#
# # Create an instance of PrintingJob
# printer = PrintingJob()
#
# # Add jobs
# printer.add_job("document1.pdf", "user1")
# printer.add_job("image2.png", "user2")
#
# # Check next job
# print("Next job:", printer.get_next_job())
#
# # Check pending jobs count
# print("Pending jobs:", printer.get_pending_jobs_count())
#
# # Mark one job as completed
# printer.mark_job_completed()
#
# # Check next job again
# print("Next job:", printer.get_next_job())
#
# # Final count
# print("Pending jobs:", printer.get_pending_jobs_count())


# define a simplified order processing new orders arrive continuously and the
# Orders need to be processed by a limited number of workers simulated
# the urgent orders must be processed before regular orders

#  MICROSOFT CRACKED


# class ProcessingOrders:
#     def __init__(self):
#         self.urgent_orders = []
#         self.normal_orders = []
# 
#     def addOrder(self, order, isUrgent: bool):
#         if isUrgent:
#             self.urgent_orders.append(order)
#         else:
#             self.normal_orders.append(order)
# 
#     def processOrder(self):
#         if self.urgent_orders:
#             while self.urgent_orders:
#                 urgent_order = self.urgent_orders.pop(0)
#                 print(f'{urgent_order}: removed (urgent)')
#         elif self.normal_orders:
#             while self.normal_orders:
#                 normal_order = self.normal_orders.pop(0)
#                 print(f'{normal_order}: removed (normal)')
#         else:
#             print("No orders to process")
# 
#     def checkNoOrder(self):
#         return not self.urgent_orders and not self.normal_orders
# 
# 
# orders = ProcessingOrders()
# 
# orders.addOrder("Order1", True)
# orders.addOrder("Order2", False)
# orders.addOrder("Order3", True)
# #
# # print("Any orders left?", not orders.checkNoOrder())
# 
# orders.processOrder()
# 
# print("Any orders left?", not orders.checkNoOrder())
# orders.processOrder()
# 
# print("Any orders left?", not orders.checkNoOrder())
# 
# orders.processOrder()
# 
# print("Any orders left?", not orders.checkNoOrder())

# g = {
#     'a':['b','c'],
#     'b':['a','d'],
#     'c':['a'],
#     'd':['b'],
# }
#

g = {}

g['a'] = []
g['b'] = []
g['c'] = []
g['d'] = []

g['a'].append('b')
g['a'].append('c')
g['b'].append('d')
g['b'].append('a')
g['c'].append('a')
g['d'].append('c')

print(g)

class Graph:
    def __init__(self):
        self.graph = {}
    def newVertex(self, what):
        if what not in self.graph:
            self.graph[what] = []
        return self.graph[what]

    def addEdge(self, where, what):

        if where not in self.graph:
            self.graph[where] = []
        self.graph[where].append(what)

        if what not in self.graph:
            self.graph[what] = []

        return self.graph

    def printGraph(self):
        print(self.graph)


g = Graph()
g.addEdge('a', 'b')
g.addEdge('a', 'c')
g.addEdge('b', 'a')
g.addEdge('b', 'd')
g.addEdge('c', 'a')
g.addEdge('d', 'c')
g.newVertex("e")


g.printGraph()


# class SearchInGraph:
#     def __init__(self):
#         self.graph = {}
#
#     def addEdge(self, where, what):

from collections import deque

class SearchInGraph:
    def __init__(self):
        self.graph = {}

    def addEdge(self, where, what):
        if where not in self.graph:
            self.graph[where] = []
        self.graph[where].append(what)

        if what not in self.graph:
            self.graph[what] = []  # Ensure all nodes exist

    def bfs(self, start):
        visited = set()
        queue = deque([start])

        print("BFS Traversal:")
        while queue:
            vertex = queue.popleft()
            if vertex not in visited:
                print(vertex, end=' ')
                visited.add(vertex)
                queue.extend([neighbor for neighbor in self.graph[vertex] if neighbor not in visited])
        print()

    def dfs_iterative(self, start):
        visited = set()
        stack = [start]

        print("DFS (iterative) Traversal:")
        while stack:
            vertex = stack.pop()
            if vertex not in visited:
                print(vertex, end=' ')
                visited.add(vertex)
                # Reverse to simulate recursive behavior (left children visited first)
                stack.extend(reversed(self.graph[vertex]))
        print()

    def printGraph(self):
        print("Graph adjacency list:")
        for vertex in self.graph:
            print(f"{vertex}: {self.graph[vertex]}")

g = SearchInGraph()
g.addEdge('a', 'b')
g.addEdge('a', 'c')
g.addEdge('b', 'd')
g.addEdge('c', 'e')
g.addEdge('e', 'f')
g.printGraph()
g.bfs('a')
g.dfs_iterative('a')
g.dfs_iterative('a')
