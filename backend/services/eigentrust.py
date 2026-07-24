import networkx as nx
import numpy as np
import pandas as pd
from typing import Dict, Tuple
from data.synthetic_data import get_data


class EigenTrustService:
    def __init__(self, max_iter: int = 100, tolerance: float = 1e-6):
        self.max_iter = max_iter
        self.tolerance = tolerance
        self.trust_graph = None
        self.local_trust_matrix = None
        self.recipient_trust_scores = {}
        self._initialized = False
        self._median_trust = 0.5

    def _initialize_graph(self):
        if self._initialized:
            return

        recipients_df, payers_df, transactions_df = get_data()

        self.trust_graph = nx.DiGraph()

        for _, recipient in recipients_df.iterrows():
            self.trust_graph.add_node(
                recipient['recipient_id'],
                node_type='recipient',
                account_age=recipient['account_age_days'],
                is_verified=recipient['is_verified'],
                has_flag_history=recipient['has_flag_history']
            )

        for _, payer in payers_df.iterrows():
            self.trust_graph.add_node(
                payer['payer_id'],
                node_type='payer',
                baseline_spending=payer['baseline_spending']
            )

        payer_satisfaction = transactions_df.groupby('payer_id').agg({
            'success': ['sum', 'count']
        }).reset_index()
        payer_satisfaction.columns = ['payer_id', 'success_count', 'total_count']
        payer_satisfaction['satisfaction'] = payer_satisfaction['success_count'] / payer_satisfaction['total_count']

        for _, tx in transactions_df.iterrows():
            payer = tx['payer_id']
            recipient = tx['recipient_id']
            satisfaction = payer_satisfaction[payer_satisfaction['payer_id'] == payer]['satisfaction'].values
            satisfaction = satisfaction[0] if len(satisfaction) > 0 else 0.5

            weight = satisfaction * 1.0
            if self.trust_graph.has_edge(payer, recipient):
                existing_weight = self.trust_graph[payer][recipient]['weight']
                new_count = self.trust_graph[payer][recipient]['count'] + 1
                self.trust_graph[payer][recipient]['weight'] = (existing_weight * (new_count - 1) + weight) / new_count
                self.trust_graph[payer][recipient]['count'] = new_count
            else:
                self.trust_graph.add_edge(payer, recipient, weight=weight, count=1)

        all_trusts = []
        for node in self.trust_graph.nodes():
            if self.trust_graph.nodes[node].get('node_type') == 'recipient':
                trust = self._compute_eigentrust_for_node(node)
                all_trusts.append(trust)

        self._median_trust = np.median(all_trusts) if all_trusts else 0.5
        self._initialized = True

    def _compute_local_trust(self, node_id: str, neighbor_ids: list) -> Dict[str, float]:
        if not neighbor_ids:
            return {}

        trust_scores = {}
        max_weight = 0

        for neighbor_id in neighbor_ids:
            if self.trust_graph.has_edge(node_id, neighbor_id):
                weight = self.trust_graph[node_id][neighbor_id]['weight']
                max_weight = max(max_weight, weight)

        if max_weight == 0:
            for neighbor_id in neighbor_ids:
                trust_scores[neighbor_id] = 1.0 / len(neighbor_ids) if neighbor_ids else 0
            return trust_scores

        for neighbor_id in neighbor_ids:
            if self.trust_graph.has_edge(node_id, neighbor_id):
                trust_scores[neighbor_id] = self.trust_graph[node_id][neighbor_id]['weight'] / max_weight
            else:
                trust_scores[neighbor_id] = 0.0

        total = sum(trust_scores.values())
        if total > 0:
            for neighbor_id in trust_scores:
                trust_scores[neighbor_id] /= total

        return trust_scores

    def _compute_eigentrust_for_node(self, node_id: str) -> float:
        predecessors = list(self.trust_graph.predecessors(node_id))

        if not predecessors:
            node_data = self.trust_graph.nodes[node_id]
            age = node_data.get('account_age', 365)
            age_factor = min(age / 365.0, 1.0)
            is_verified = node_data.get('is_verified', False)
            has_flag = node_data.get('has_flag_history', False)

            trust = 0.5 * age_factor
            if is_verified:
                trust *= 1.2
            if has_flag:
                trust *= 0.5
            return np.clip(trust, 0, 1)

        local_trust = self._compute_local_trust(node_id, predecessors)

        if not local_trust:
            return 0.5

        trust_vector = np.array([local_trust.get(pred, 0) for pred in predecessors])
        trust_vector = trust_vector / (np.linalg.norm(trust_vector) + 1e-10)

        transition_matrix = np.zeros((len(predecessors), len(predecessors)))
        for i, pred_i in enumerate(predecessors):
            pred_predecessors = list(self.trust_graph.predecessors(pred_i))
            if pred_predecessors:
                pred_local_trust = self._compute_local_trust(pred_i, pred_predecessors)
                for j, pred_j in enumerate(predecessors):
                    if pred_j in pred_local_trust:
                        transition_matrix[i, j] = pred_local_trust[pred_j]

        row_sums = transition_matrix.sum(axis=1, keepdims=True)
        row_sums[row_sums == 0] = 1
        transition_matrix = transition_matrix / row_sums

        try:
            eigenvalues, eigenvectors = np.linalg.eig(transition_matrix.T)
            stationary_idx = np.argmax(np.real(eigenvalues))
            stationary_vector = np.real(eigenvectors[:, stationary_idx])
            stationary_vector = stationary_vector / (np.sum(stationary_vector) + 1e-10)
            stationary_vector = np.abs(stationary_vector)

            eigentrust_scores = np.dot(trust_vector, stationary_vector) * len(predecessors)
        except:
            eigentrust_scores = np.mean(trust_vector)

        node_data = self.trust_graph.nodes[node_id]
        age_factor = min(node_data.get('account_age', 365) / 365.0, 1.0)
        verification_factor = 1.2 if node_data.get('is_verified', False) else 0.8
        flag_penalty = 0.5 if node_data.get('has_flag_history', False) else 1.0

        final_score = np.clip(eigentrust_scores * age_factor * verification_factor * flag_penalty, 0, 1)

        if np.isnan(final_score):
            final_score = 0.5

        return float(final_score)

    def compute_eigentrust(self, recipient_id: str) -> float:
        self._initialize_graph()

        if recipient_id not in self.trust_graph:
            return 0.3

        return self._compute_eigentrust_for_node(recipient_id)

    def compute_trust_for_new_recipient(self, account_age_days: int, is_verified: bool = False, has_flag_history: bool = False) -> float:
        self._initialize_graph()

        if account_age_days <= 7:
            base_trust = 0.35
        elif account_age_days <= 30:
            base_trust = 0.45
        elif account_age_days <= 90:
            base_trust = 0.55
        else:
            base_trust = self._median_trust

        verification_factor = 1.15 if is_verified else 0.85
        flag_penalty = 0.5 if has_flag_history else 1.0

        trust = base_trust * verification_factor * flag_penalty

        return float(np.clip(trust, 0.1, 0.95))

    def get_trust_score(self, recipient_id: str, account_age_days: int = None) -> float:
        if not self._initialized:
            self._initialize_graph()

        if recipient_id in self.recipient_trust_scores:
            return self.recipient_trust_scores[recipient_id]

        if recipient_id not in self.trust_graph:
            return self.compute_trust_for_new_recipient(
                account_age_days if account_age_days is not None else 30,
                is_verified=False,
                has_flag_history=False
            )

        return self.compute_eigentrust(recipient_id)

    def compute_all_recipient_trust(self) -> Dict[str, float]:
        self._initialize_graph()

        recipients = [n for n in self.trust_graph.nodes() if self.trust_graph.nodes[n].get('node_type') == 'recipient']

        for recipient_id in recipients:
            self.recipient_trust_scores[recipient_id] = self.compute_eigentrust(recipient_id)

        return self.recipient_trust_scores

    def get_trust_scores_by_age(self, age_1: int, age_2: int) -> Tuple[float, float]:
        trust_1 = self.compute_trust_for_new_recipient(age_1)
        trust_2 = self.compute_trust_for_new_recipient(age_2)
        return trust_1, trust_2


eigentrust_service = EigenTrustService()
