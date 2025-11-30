from sqlalchemy.orm import Session
from sqlalchemy import func
import random
from models import Lead, Contact, Operator, Source, OperatorSourceWeight
from schemas import ContactCreate


class DistributionService:
    def __init__(self, db: Session):
        self.db = db

    def find_or_create_lead(self, contact_data: ContactCreate) -> Lead:
        """Находит или создает лида по external_id, phone или email"""
        lead = None

        # Поиск по external_id
        if contact_data.external_id:
            lead = self.db.query(Lead).filter(
                Lead.external_id == contact_data.external_id
            ).first()

        # Поиск по phone
        if not lead and contact_data.phone:
            lead = self.db.query(Lead).filter(
                Lead.phone == contact_data.phone
            ).first()

        # Поиск по email
        if not lead and contact_data.email:
            lead = self.db.query(Lead).filter(
                Lead.email == contact_data.email
            ).first()

        # Создание нового лида
        if not lead:
            lead = Lead(
                external_id=contact_data.external_id,
                phone=contact_data.phone,
                email=contact_data.email
            )
            self.db.add(lead)
            self.db.commit()
            self.db.refresh(lead)

        return lead

    def get_operator_load(self, operator_id: int) -> int:
        """Получает текущую нагрузку оператора (количество активных обращений)"""
        return self.db.query(Contact).filter(
            Contact.operator_id == operator_id,
            Contact.status.in_(["new", "in_progress"])
        ).count()

    def get_available_operators(self, source_id: int) -> list:
        """Получает доступных операторов для источника с учетом лимитов"""
        # Получаем операторов с весами для данного источника
        operator_weights = self.db.query(OperatorSourceWeight).filter(
            OperatorSourceWeight.source_id == source_id
        ).all()

        available_operators = []

        for ow in operator_weights:
            operator = ow.operator
            # Проверяем активность и лимит
            if operator.is_active:
                current_load = self.get_operator_load(operator.id)
                if current_load < operator.max_leads:
                    available_operators.append({
                        'operator': operator,
                        'weight': ow.weight,
                        'current_load': current_load
                    })

        return available_operators

    def select_operator(self, available_operators: list) -> Operator:
        """Выбирает оператора по весовому распределению"""
        if not available_operators:
            return None

        # Создаем взвешенный список
        weighted_list = []
        for op_data in available_operators:
            weighted_list.extend([op_data['operator']] * op_data['weight'])

        # Случайный выбор с учетом весов
        return random.choice(weighted_list)

    def distribute_contact(self, contact_data: ContactCreate) -> dict:
        """Основной метод распределения обращения"""
        # Находим или создаем лида
        lead = self.find_or_create_lead(contact_data)

        # Получаем доступных операторов
        available_operators = self.get_available_operators(contact_data.source_id)

        # Выбираем оператора
        selected_operator = self.select_operator(available_operators)

        # Создаем обращение
        contact = Contact(
            lead_id=lead.id,
            source_id=contact_data.source_id,
            operator_id=selected_operator.id if selected_operator else None,
            message=contact_data.message,
            status="new" if selected_operator else "no_operator"
        )

        self.db.add(contact)
        self.db.commit()
        self.db.refresh(contact)

        return {
            "contact": contact,
            "assigned_operator": selected_operator,
            "success": selected_operator is not None,
            "message": "Operator assigned successfully" if selected_operator else "No available operators"
        }
