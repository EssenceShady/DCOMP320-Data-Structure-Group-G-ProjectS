"""
main.py  -  DCOMP320 Data Structures and Algorithms Final Project
Tower of Hanoi | Tree Traversals | Huffman Coding | Dijkstra and Prim

Run:  py main.py
"""
import tower_of_hanoi
import tree_traversals
import huffman
import graphs

MENU = """
==============================================
 DCOMP320 FINAL PROJECT - GROUP G PROJECT
==============================================
 1. Problem 1 - Tower of Hanoi (Recursion)
 2. Problem 2 - Binary Tree Traversals
 3. Problem 3 - Huffman Coding
 4. Problem 4 - Dijkstra's and Prim's Algorithms
 5. Run ALL problems
 0. Exit
"""


def main():
    while True:
        print(MENU)
        try:
            choice = input("Choose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if choice == "1":
            tower_of_hanoi.run()
        elif choice == "2":
            tree_traversals.run()
        elif choice == "3":
            huffman.run()
        elif choice == "4":
            graphs.run()
        elif choice == "5":
            tower_of_hanoi.run()
            tree_traversals.run()
            huffman.run()
            graphs.run()
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()
