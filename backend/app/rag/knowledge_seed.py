"""
Pre-seeded curated technical interview knowledge base for CS Core topics:
- Data Structures & Algorithms (DSA)
- Database Management Systems (DBMS)
- Object-Oriented Programming (OOP)
- Operating Systems (OS)
- Computer Networks (NETWORKS)
"""

SEED_KNOWLEDGE_DOCUMENTS = [
    # ==========================
    # DSA (Data Structures & Algorithms)
    # ==========================
    {
        "topic": "DSA",
        "title": "DSA - Dynamic Programming & Memoization",
        "content": (
            "Dynamic Programming (DP) solves complex problems by breaking them down into overlapping subproblems "
            "and optimal substructure. Two main approaches exist: 1) Top-Down with Memoization (recursive with cache), "
            "2) Bottom-Up with Tabulation (iterative building from base cases). "
            "Classic interview problems include 0/1 Knapsack (O(n*W) time and space, space optimizable to O(W)), "
            "Longest Common Subsequence (LCS, O(m*n) time), Coin Change (unbounded knapsack), and Longest Increasing "
            "Subsequence (O(n log n) with patient sorting/binary search). Key technique: identify state dimensions, "
            "base cases, and transition equation."
        )
    },
    {
        "topic": "DSA",
        "title": "DSA - Graph Traversals & Shortest Paths",
        "content": (
            "Graphs can be represented via Adjacency Lists (O(V+E) space) or Adjacency Matrix (O(V^2) space). "
            "Breadth-First Search (BFS) uses a FIFO queue to find unweighted shortest paths in O(V+E). "
            "Depth-First Search (DFS) uses recursion or stack for cycle detection, topological sorting (Kahn's or DFS with finish times), "
            "and connected components. Dijkstra's Algorithm finds single-source shortest paths in non-negative weighted graphs "
            "using a Min-Heap priority queue in O((V+E) log V). Bellman-Ford handles negative edge weights in O(V*E) and detects negative cycles. "
            "A* search enhances Dijkstra using an admissible heuristic."
        )
    },
    {
        "topic": "DSA",
        "title": "DSA - Trees & Binary Search Trees (BST)",
        "content": (
            "Binary Search Trees maintain the invariant that left subtree keys < node key < right subtree keys. "
            "Average search, insert, and delete take O(log n), but degrade to O(n) in skewed trees. "
            "Self-balancing trees (AVL, Red-Black Trees) guarantee O(log n) worst-case time by performing tree rotations. "
            "Tree traversals: In-order (sorted order for BST), Pre-order (serialization), Post-order (bottom-up evaluations), "
            "Level-order (BFS). Lowest Common Ancestor (LCA) in BST takes O(h) time by comparing values, while in general binary trees "
            "it uses post-order recursive divide-and-conquer."
        )
    },
    {
        "topic": "DSA",
        "title": "DSA - Two Pointers, Sliding Window, and Monotonic Queue",
        "content": (
            "Two Pointers technique is ideal for sorted arrays, palindrome checking, and linked list cycle detection (Floyd's Tortoise and Hare). "
            "Sliding Window solves subarray/substring optimization problems in O(n) time by expanding right pointer and contracting left pointer "
            "based on window validity (e.g., Minimum Window Substring, Longest Substring Without Repeating Characters). "
            "Monotonic Stack/Queue maintains elements in strictly increasing or decreasing order to solve Next Greater Element, "
            "Daily Temperatures, and Sliding Window Maximum in linear O(n) amortized time."
        )
    },
    {
        "topic": "DSA",
        "title": "DSA - Heap & Priority Queue & LRU Cache",
        "content": (
            "A Binary Heap is a complete binary tree satisfying the heap property (Min-Heap or Max-Heap). "
            "Insert and extract-min take O(log n) time; peek takes O(1); heapify array takes O(n) time. "
            "Top K Frequent Elements and Kth Largest Element can be solved in O(n log k) using a Min-Heap of size k. "
            "LRU (Least Recently Used) Cache is implemented using a combination of a HashMap (O(1) key-to-node lookup) "
            "and a Doubly Linked List (O(1) node removal and insertion to the head for most recent access)."
        )
    },

    # ==========================
    # DBMS (Database Management Systems)
    # ==========================
    {
        "topic": "DBMS",
        "title": "DBMS - ACID Properties & Transaction Management",
        "content": (
            "ACID properties ensure database transaction reliability: "
            "1) Atomicity: All operations succeed or all roll back (managed via WAL - Write-Ahead Logging). "
            "2) Consistency: Transitions database from one valid state to another satisfying constraints. "
            "3) Isolation: Concurrent transactions do not interfere with each other. "
            "4) Durability: Committed transactions persist even across system crashes (via checkpointing and fsync to disk). "
            "Transaction states: Active, Partially Committed, Committed, Failed, Aborted."
        )
    },
    {
        "topic": "DBMS",
        "title": "DBMS - Transaction Isolation Levels & Concurrency Anomalies",
        "content": (
            "ANSI SQL defines four isolation levels to handle concurrency anomalies: "
            "1) Read Uncommitted: vulnerable to Dirty Reads (reading uncommitted data). "
            "2) Read Committed: prevents Dirty Reads; vulnerable to Non-Repeatable Reads (row values change between reads). "
            "3) Repeatable Read: prevents Non-Repeatable Reads via snapshot isolation / shared locks; vulnerable to Phantom Reads (new rows appear in range queries). "
            "4) Serializable: strictest level, executes transactions as if serial (via 2-Phase Locking (2PL) or Serializable Snapshot Isolation (SSI))."
        )
    },
    {
        "topic": "DBMS",
        "title": "DBMS - Indexing & B+ Trees vs Hash Indexing",
        "content": (
            "B+ Tree indexes are the standard in relational databases (PostgreSQL, MySQL InnoDB) because: "
            "1) All data records are stored in leaf nodes, which are linked as a doubly linked list, enabling O(log n) search and fast O(log n + k) range queries. "
            "2) High fan-out keeps tree height low (3-4 levels), minimizing costly disk I/O operations. "
            "Hash Indexing provides O(1) point lookups but cannot support range queries (<, >, BETWEEN) or sorting. "
            "Clustered Index determines physical order of data on disk (one per table, usually primary key), while Secondary (Non-clustered) indexes "
            "store secondary key pointing to primary key or row pointer."
        )
    },
    {
        "topic": "DBMS",
        "title": "DBMS - Normalization & Database Design",
        "content": (
            "Normalization reduces data redundancy and prevents insert, update, and delete anomalies. "
            "1NF (First Normal Form): Atomic values (no repeating groups/arrays). "
            "2NF: 1NF + No partial functional dependency (all non-key attributes fully depend on candidate key). "
            "3NF: 2NF + No transitive functional dependency (non-key attributes do not depend on other non-key attributes). "
            "BCNF (Boyce-Codd): Stricter 3NF where for every functional dependency X -> Y, X must be a super key. "
            "Denormalization intentionally adds redundancy to optimize read-heavy systems and eliminate expensive multi-table JOINs."
        )
    },

    # ==========================
    # OOP (Object-Oriented Programming)
    # ==========================
    {
        "topic": "OOP",
        "title": "OOP - Four Core Pillars",
        "content": (
            "The 4 fundamental pillars of OOP are: "
            "1) Encapsulation: Bundling data (attributes) and methods that operate on data within a class, restricting direct access via access modifiers (private, protected, public). "
            "2) Abstraction: Hiding internal implementation details and exposing only essential interfaces (using abstract classes and interfaces). "
            "3) Inheritance: Deriving new classes from existing ones to promote code reusability (is-a relationship). "
            "4) Polymorphism: Ability of objects to take many forms; includes Compile-time (Method Overloading) and Runtime (Method Overriding via dynamic dispatch / virtual method tables)."
        )
    },
    {
        "topic": "OOP",
        "title": "OOP - SOLID Principles",
        "content": (
            "SOLID design principles create maintainable, scalable OOP architectures: "
            "1) S - Single Responsibility Principle (SRP): A class should have one, and only one, reason to change. "
            "2) O - Open/Closed Principle (OCP): Software entities should be open for extension, but closed for modification. "
            "3) L - Liskov Substitution Principle (LSP): Subtypes must be substitutable for their base types without altering program correctness. "
            "4) I - Interface Segregation Principle (ISP): Clients should not be forced to depend on interfaces they do not use (prefer small, role-specific interfaces). "
            "5) D - Dependency Inversion Principle (DIP): High-level modules should not depend on low-level modules; both should depend on abstractions."
        )
    },
    {
        "topic": "OOP",
        "title": "OOP - Key Design Patterns (GoF)",
        "content": (
            "Creational: "
            "- Factory Method: defines an interface for creating an object, but lets subclasses alter the type. "
            "- Singleton: ensures a class has only one instance with a global access point (thread-safe with double-checked locking). "
            "Structural: "
            "- Adapter: allows incompatible interfaces to work together. "
            "- Decorator: dynamically attaches additional responsibilities to an object without subclassing. "
            "Behavioral: "
            "- Observer: defines a 1-to-many dependency where state change in subject notifies all observers (pub-sub). "
            "- Strategy: defines a family of algorithms, encapsulates each, and makes them interchangeable at runtime."
        )
    },

    # ==========================
    # OS (Operating Systems)
    # ==========================
    {
        "topic": "OS",
        "title": "OS - Processes vs Threads & Context Switching",
        "content": (
            "A Process is an executing program instance with its own dedicated memory address space (Text/Code, Data, Heap, Stack) "
            "and Process Control Block (PCB). "
            "A Thread is a lightweight execution unit within a process; threads of the same process share the Text, Data, and Heap memory, "
            "but each has its own private Stack and Program Counter (PC). "
            "Context Switching: Saving the CPU state (registers, PC) of the running process/thread and restoring the state of the next ready process/thread. "
            "Process context switching is more expensive than thread context switching because it requires invalidating the CPU TLB (Translation Lookaside Buffer) "
            "and switching memory page tables."
        )
    },
    {
        "topic": "OS",
        "title": "OS - Concurrency, Deadlocks & Synchronization",
        "content": (
            "Concurrency issues arise in critical sections when multiple threads access shared mutable data without synchronization (Race Conditions). "
            "Primitives: Mutex (binary locking with ownership), Counting Semaphore (signaling mechanism for resource pools), "
            "Spinlock (busy-waits in tight loop, efficient for very short durations on multi-core CPUs). "
            "Deadlock occurs when processes are blocked waiting for resources held by each other. "
            "Coffman's 4 Necessary Conditions for Deadlock: "
            "1) Mutual Exclusion, 2) Hold and Wait, 3) No Preemption, 4) Circular Wait. "
            "Handling strategies: Deadlock Prevention (break one of 4 conditions), Avoidance (Banker's Algorithm checking safe states), "
            "Detection & Recovery (Resource Allocation Graph cycle detection and process termination)."
        )
    },
    {
        "topic": "OS",
        "title": "OS - Memory Management & Virtual Memory",
        "content": (
            "Virtual Memory abstracts physical RAM by giving each process a large, contiguous virtual address space. "
            "The Memory Management Unit (MMU) translates virtual addresses to physical addresses using Page Tables. "
            "The Translation Lookaside Buffer (TLB) acts as a high-speed hardware cache for page table lookups. "
            "Paging divides virtual memory into fixed-size pages (typically 4KB) mapped to physical frames. "
            "A Page Fault occurs when a referenced page is not loaded in physical RAM, causing the OS to fetch it from swap disk. "
            "Page Replacement Algorithms: FIFO, LRU (approximated by Clock/Second-Chance algorithm), Optimal (Belady's). "
            "Thrashing occurs when the system spends more time swapping pages in/out than executing user code."
        )
    },

    # ==========================
    # Computer Networks (NETWORKS)
    # ==========================
    {
        "topic": "NETWORKS",
        "title": "NETWORKS - OSI & TCP/IP Model Layers",
        "content": (
            "The OSI 7-Layer Model: "
            "1) Physical (bits, cables), 2) Data Link (frames, MAC addresses, Ethernet, switches), "
            "3) Network (packets, IP addresses, routing, ICMP), 4) Transport (segments, TCP/UDP, port numbers), "
            "5) Session, 6) Presentation (encryption/TLS, formatting), 7) Application (HTTP, DNS, SSH, FTP). "
            "TCP/IP 4-Layer Model: Network Interface -> Internet (IP) -> Transport (TCP/UDP) -> Application (HTTP/DNS). "
            "Encapsulation wraps headers at each layer moving down the stack; Decapsulation unwraps headers moving up."
        )
    },
    {
        "topic": "NETWORKS",
        "title": "NETWORKS - TCP 3-Way Handshake, Teardown & Reliability",
        "content": (
            "TCP is connection-oriented, reliable, and byte-stream oriented. "
            "3-Way Handshake Connection Establishment: "
            "1) Client sends SYN (Seq=x) -> State: SYN_SENT. "
            "2) Server responds with SYN-ACK (Seq=y, Ack=x+1) -> State: SYN_RCVD. "
            "3) Client sends ACK (Ack=y+1) -> State: ESTABLISHED. "
            "4-Way Handshake Teardown: "
            "1) Client sends FIN -> Server sends ACK (CLOSE_WAIT). "
            "2) Server sends FIN -> Client sends ACK and enters TIME_WAIT (2*MSL duration to ensure server receives final ACK and drain stale segments). "
            "Reliability mechanisms: Sequence numbers, Cumulative ACKs, Retransmission timers (RTO), Flow Control (Sliding Window), "
            "and Congestion Control (Slow Start, Congestion Avoidance, Fast Retransmit, Fast Recovery)."
        )
    },
    {
        "topic": "NETWORKS",
        "title": "NETWORKS - DNS, HTTP/1.1 vs HTTP/2 vs HTTP/3 & WebSockets",
        "content": (
            "DNS (Domain Name System) translates hostnames to IP addresses over UDP port 53. Lookup hierarchy: "
            "Browser Cache -> OS Cache -> Recursive Resolver (ISP) -> Root Server (.) -> TLD Server (.com) -> Authoritative Server. "
            "HTTP Evolutions: "
            "- HTTP/1.1: Persistent connections (Keep-Alive), chunked transfer, but suffers from Head-of-Line (HoL) blocking at application layer. "
            "- HTTP/2: Binary framing, header compression (HPACK), multiplexed streams over a single TCP connection, server push. "
            "- HTTP/3: Runs over QUIC (built on top of UDP), eliminates TCP HoL blocking, fast 0-RTT/1-RTT connection setup, built-in TLS 1.3 encryption. "
            "WebSockets: Full-duplex, persistent bidirectional TCP communication initiated via an HTTP Upgrade handshake."
        )
    }
]
