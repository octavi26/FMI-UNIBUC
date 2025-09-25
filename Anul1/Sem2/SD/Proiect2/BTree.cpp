#include "BTree.h"
#include <climits>

BTreeNode::BTreeNode(int _t, bool _leaf) {
    t = _t;
    leaf = _leaf;
    key = new int[2 * t - 1];
    child = new BTreeNode *[2 * t];
    n = 0;
}

BTree::BTree(int _t) {
    root = nullptr;
    t = _t;
}

void BTree::insert(int k) {
    if (!root) {
        root = new BTreeNode(t, true);
        root->key[0] = k;
        root->n = 1;
    } else {
        if (root->n == 2 * t - 1) {
            BTreeNode *s = new BTreeNode(t, false);
            s->child[0] = root;
            s->splitChild(0);
            int i = 0;
            if (s->key[0] < k)
                i++;
            s->child[i]->insert(k);
            root = s;
        } else {
            root->insert(k);
        }
    }
}

void BTreeNode::insert(int k) {
    int i = n - 1;
    if (leaf) {
        while (i >= 0 && key[i] > k) {
            key[i + 1] = key[i];
            i--;
        }
        key[i + 1] = k;
        n++;
    } else {
        while (i >= 0 && key[i] > k)
            i--;
        if (child[i + 1]->n == 2 * t - 1) {
            splitChild(i + 1);
            if (key[i + 1] < k)
                i++;
        }
        child[i + 1]->insert(k);
    }
}

void BTreeNode::splitChild(int i) {
    BTreeNode *y = child[i];
    BTreeNode *z = new BTreeNode(t, y->leaf);
    z->n = t - 1;

    for (int j = 0; j < t - 1; j++)
        z->key[j] = y->key[j + t];

    if (!y->leaf) {
        for (int j = 0; j < t; j++)
            z->child[j] = y->child[j + t];
    }

    y->n = t - 1;

    for (int j = n; j >= i + 1; j--)
        child[j + 1] = child[j];

    child[i + 1] = z;

    for (int j = n - 1; j >= i; j--)
        key[j + 1] = key[j];

    key[i] = y->key[t - 1];
    n++;
}

BTreeNode* BTreeNode::search(int k) {
    int i = 0;
    while (i < n && k > key[i])
        i++;
    if (i < n && key[i] == k)
        return this;
    if (leaf)
        return nullptr;
    return child[i]->search(k);
}

bool BTree::search(int k) {
    return (root == nullptr) ? false : root->search(k) != nullptr;
}

int BTree::largestSmallerThanX(int x) {
    return (root == nullptr) ? INT_MIN : root->largestSmallesThanX(x);
}

int BTreeNode::largestSmallesThanX(int x) {
    int res = INT_MIN;
    for (int i = 0; i < n; i++) {
        if (key[i] < x)
            res = std::max(res, key[i]);
    }
    if (!leaf) {
        for (int i = 0; i <= n; i++) {
            res = std::max(res, child[i]->largestSmallesThanX(x));
        }
    }
    return res;
}

int BTree::smallestLargerThanX(int x) {
    return (root == nullptr) ? INT_MAX : root->smallestLargerThanX(x);
}

int BTreeNode::smallestLargerThanX(int x) {
    int res = INT_MAX;
    for (int i = 0; i < n; i++) {
        if (key[i] > x)
            res = std::min(res, key[i]);
    }
    if (!leaf) {
        for (int i = 0; i <= n; i++) {
            res = std::min(res, child[i]->smallestLargerThanX(x));
        }
    }
    return res;
}

void BTree::traverse(int x, int y) {
    if (root != nullptr)
        root->traverse(x, y);
}

void BTreeNode::traverse(int x, int y) {
    int i;
    for (i = 0; i < n; i++) {
        if (!leaf)
            child[i]->traverse(x, y);
        if (key[i] >= x && key[i] <= y)
            std::cout << key[i] << " ";
    }
    if (!leaf)
        child[i]->traverse(x, y);
}

void BTree::remove(int k) {
    if (!root)
        return;
    root->remove(k);
    if (root->n == 0) {
        BTreeNode *tmp = root;
        if (root->leaf)
            root = nullptr;
        else
            root = root->child[0];
        delete tmp;
    }
}

void BTreeNode::remove(int k) {
    int idx = 0;
    while (idx < n && key[idx] < k)
        ++idx;
    if (idx < n && key[idx] == k) {
        if (leaf)
            removeFromLeaf(idx);
        else
            removeFromNonLeaf(idx);
    } else {
        if (leaf)
            return;
        bool flag = ((idx == n) ? true : false);
        if (child[idx]->n < t)
            fill(idx);
        if (flag && idx > n)
            child[idx - 1]->remove(k);
        else
            child[idx]->remove(k);
    }
}

void BTreeNode::removeFromLeaf(int idx) {
    for (int i = idx + 1; i < n; ++i)
        key[i - 1] = key[i];
    n--;
}

void BTreeNode::removeFromNonLeaf(int idx) {
    int k = key[idx];
    if (child[idx]->n >= t) {
        int pred = child[idx]->key[child[idx]->n - 1];
        key[idx] = pred;
        child[idx]->remove(pred);
    } else if (child[idx + 1]->n >= t) {
        int succ = child[idx + 1]->key[0];
        key[idx] = succ;
        child[idx + 1]->remove(succ);
    } else {
        merge(idx);
        child[idx]->remove(k);
    }
}

void BTreeNode::fill(int idx) {
    if (idx != 0 && child[idx - 1]->n >= t)
        borrowFromPrev(idx);
    else if (idx != n && child[idx + 1]->n >= t)
        borrowFromNext(idx);
    else {
        if (idx != n)
            merge(idx);
        else
            merge(idx - 1);
    }
}

void BTreeNode::borrowFromPrev(int idx) {
    BTreeNode *c = child[idx];
    BTreeNode *sibling = child[idx - 1];

    for (int i = c->n - 1; i >= 0; --i)
        c->key[i + 1] = c->key[i];

    if (!c->leaf) {
        for (int i = c->n; i >= 0; --i)
            c->child[i + 1] = c->child[i];
    }

    c->key[0] = key[idx - 1];
    if (!c->leaf)
        c->child[0] = sibling->child[sibling->n];

    key[idx - 1] = sibling->key[sibling->n - 1];
    c->n += 1;
    sibling->n -= 1;
}

void BTreeNode::borrowFromNext(int idx) {
    BTreeNode *c = child[idx];
    BTreeNode *sibling = child[idx + 1];

    c->key[c->n] = key[idx];
    if (!c->leaf)
        c->child[c->n + 1] = sibling->child[0];

    key[idx] = sibling->key[0];
    for (int i = 1; i < sibling->n; ++i)
        sibling->key[i - 1] = sibling->key[i];

    if (!sibling->leaf) {
        for (int i = 1; i <= sibling->n; ++i)
            sibling->child[i - 1] = sibling->child[i];
    }

    c->n += 1;
    sibling->n -= 1;
}

void BTreeNode::merge(int idx) {
    BTreeNode *c = child[idx];
    BTreeNode *sibling = child[idx + 1];

    c->key[t - 1] = key[idx];
    for (int i = 0; i < sibling->n; ++i)
        c->key[i + t] = sibling->key[i];

    if (!c->leaf) {
        for (int i = 0; i <= sibling->n; ++i)
            c->child[i + t] = sibling->child[i];
    }

    for (int i = idx + 1; i < n; ++i)
        key[i - 1] = key[i];
    for (int i = idx + 2; i <= n; ++i)
        child[i - 1] = child[i];

    c->n += sibling->n + 1;
    n--;
    delete sibling;
}

int BTree::min() {
    if (!root)
        return INT_MIN;
    BTreeNode *curr = root;
    while (!curr->leaf)
        curr = curr->child[0];
    return curr->key[0];
}

int BTree::max() {
    if (!root)
        return INT_MAX;
    BTreeNode *curr = root;
    while (!curr->leaf)
        curr = curr->child[curr->n];
    return curr->key[curr->n - 1];
}
