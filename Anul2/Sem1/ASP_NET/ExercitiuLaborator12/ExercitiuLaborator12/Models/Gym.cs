using System.ComponentModel.DataAnnotations;

namespace ExercitiuLaborator12.Models
{
    public class Gym
    {
        [Key]
        public int Id { get; set; }

        [Required(ErrorMessage = "Numele salii este obligatoriu")] 
        public string Nume { get; set; }

        public ICollection<Membership>? Memberships { get; set; }
    }
}