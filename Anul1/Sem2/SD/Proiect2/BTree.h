#ifndef BTREE_H
#define BTREE_H

#include <iostream>
#include <algorithm>

class BTreeNode {
    int n;
    int *key;
    int t;
    BTreeNode **child;
    bool leaf;

    BTreeNode(int _t, bool _leaf);
    void splitChild(int i);
    void insert(int k);
    BTreeNode* search(int k);
    int largestSmallesThanX(int x);
    int smallestLargerThanX(int x);
    void traverse(int x, int y);
    void removeFromLeaf(int idx);
    void removeFromNonLeaf(int idx);
    void merge(int idx);
    void borrowFromPrev(int idx);
    void borrowFromNext(int idx);
    void fill(int idx);
    void remove(int k);

    friend class BTree;
};

class BTree {
    BTreeNode* root;
    int t;

public:
    BTree(int _t);
    bool search(int k);
    int largestSmallerThanX(int x);
    int smallestLargerThanX(int x);
    void traverse(int x, int y);
    void insert(int k);
    int min();
    int max();
    void remove(int k);
};

#endif // BTREE_H
