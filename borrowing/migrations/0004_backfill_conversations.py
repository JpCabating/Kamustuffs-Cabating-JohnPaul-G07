from django.db import migrations


def backfill_conversations(apps, schema_editor):
    alias = schema_editor.connection.alias
    requests = apps.get_model("borrowing", "BorrowRequest").objects.using(alias)
    conversation_model = apps.get_model("borrowing", "Conversation")
    conversations = conversation_model.objects.using(alias)
    batch = []
    for pk in requests.order_by("pk").values_list("pk", flat=True).iterator(chunk_size=1000):
        batch.append(conversation_model(borrow_request_id=pk))
        if len(batch) == 1000:
            conversations.bulk_create(batch, ignore_conflicts=True)
            batch.clear()
    if batch:
        conversations.bulk_create(batch, ignore_conflicts=True)


class Migration(migrations.Migration):
    dependencies = [("borrowing", "0003_conversation_message")]
    operations = [migrations.RunPython(backfill_conversations, migrations.RunPython.noop)]
